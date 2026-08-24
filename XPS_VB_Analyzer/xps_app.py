"""
xps_app.py - XPS 自动分峰主程序 (通用解耦架构)
"""
import sys
import io
import os
import numpy as np
from scipy.optimize import curve_fit
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QFileDialog, QComboBox, QDoubleSpinBox, QSpinBox,
    QGroupBox, QFormLayout, QTextEdit, QMessageBox
)
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from xps_database import ELEMENT_DATABASE, compute_iterative_shirley_bg

plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['mathtext.fontset'] = 'stix'


class XPSFitterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("XPS 自动分峰系统 (V 2p & O 1s 联合解耦物理版)")
        self.resize(1360, 920)

        self.raw_x = None
        self.raw_y = None
        self.raw_matrix = None
        self.fit_x = None
        self.fit_y = None
        self.fit_bg = None
        self.last_fit_export_data = None
        
        self.dynamic_spinboxes = {}

        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        left_panel = QVBoxLayout()

        # 1. 轨道选择与数据加载
        file_group = QGroupBox("1. 数据加载与分析轨道")
        file_layout = QVBoxLayout()
        
        self.combo_element = QComboBox()
        self.combo_element.addItems(list(ELEMENT_DATABASE.keys()))
        self.combo_element.currentIndexChanged.connect(self.on_element_changed)

        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("读取数据文件")
        self.btn_load.clicked.connect(self.load_file)
        self.btn_paste = QPushButton("粘贴剪贴板")
        self.btn_paste.clicked.connect(self.load_from_clipboard)
        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_paste)

        self.combo_dataset = QComboBox()
        self.combo_dataset.addItems(["数据集 A (列1, 列2)", "数据集 B (列3, 列4)"])
        self.combo_dataset.currentIndexChanged.connect(self.switch_dataset)

        file_layout.addWidget(self.combo_element)
        file_layout.addLayout(btn_layout)
        file_layout.addWidget(self.combo_dataset)
        file_group.setLayout(file_layout)
        left_panel.addWidget(file_group)

        # 2. 结合能区间设定与背景控制
        region_group = QGroupBox("2. 区间与背景控制")
        region_layout = QFormLayout()

        self.spin_range_min = QDoubleSpinBox()
        self.spin_range_min.setRange(50.0, 1200.0)
        self.spin_range_min.valueChanged.connect(self.update_region)

        self.spin_range_max = QDoubleSpinBox()
        self.spin_range_max.setRange(50.0, 1200.0)
        self.spin_range_max.valueChanged.connect(self.update_region)

        self.spin_bg_window = QSpinBox()
        self.spin_bg_window.setRange(1, 25)
        self.spin_bg_window.setValue(7)
        self.spin_bg_window.valueChanged.connect(self.update_region)

        self.spin_bg_offset = QDoubleSpinBox()
        self.spin_bg_offset.setRange(-10000.0, 10000.0)
        self.spin_bg_offset.setSingleStep(10.0)
        self.spin_bg_offset.setValue(0.0)
        self.spin_bg_offset.valueChanged.connect(self.update_region)

        region_layout.addRow("Min BE (eV):", self.spin_range_min)
        region_layout.addRow("Max BE (eV):", self.spin_range_max)
        region_layout.addRow("端点平滑点数:", self.spin_bg_window)
        region_layout.addRow("背景上下平移:", self.spin_bg_offset)
        region_group.setLayout(region_layout)
        left_panel.addWidget(region_group)

        # 3. 动态参数容器
        self.dynamic_param_container = QWidget()
        self.dynamic_param_layout = QVBoxLayout(self.dynamic_param_container)
        self.dynamic_param_layout.setContentsMargins(0, 0, 0, 0)
        left_panel.addWidget(self.dynamic_param_container)

        # 4. 执行运算与结果导出
        fit_group = QGroupBox("5. 执行运算与结果导出")
        fit_layout = QVBoxLayout()
        
        self.btn_fit = QPushButton("开始高精度拟合")
        self.btn_fit.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 9px; border-radius: 4px;")
        self.btn_fit.clicked.connect(self.run_fit)

        self.btn_export = QPushButton("导出拟合数据 (TXT / CSV)")
        self.btn_export.setStyleSheet("background-color: #059669; color: white; font-weight: bold; padding: 9px; border-radius: 4px;")
        self.btn_export.clicked.connect(self.export_data)

        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        
        fit_layout.addWidget(self.btn_fit)
        fit_layout.addWidget(self.btn_export)
        fit_layout.addWidget(self.result_text)
        fit_group.setLayout(fit_layout)
        left_panel.addWidget(fit_group)

        left_widget = QWidget()
        left_widget.setLayout(left_panel)
        left_widget.setFixedWidth(380)
        main_layout.addWidget(left_widget)

        self.figure, self.ax = plt.subplots(figsize=(7.5, 5.5), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas)

        self.on_element_changed()

    def on_element_changed(self):
        elem_name = self.combo_element.currentText()
        if elem_name not in ELEMENT_DATABASE: return

        cfg = ELEMENT_DATABASE[elem_name]

        r_min, r_max = cfg["range_default"]
        self.spin_range_min.blockSignals(True)
        self.spin_range_max.blockSignals(True)
        self.spin_range_min.setValue(r_min)
        self.spin_range_max.setValue(r_max)
        self.spin_range_min.blockSignals(False)
        self.spin_range_max.blockSignals(False)

        self.dynamic_spinboxes.clear()
        while self.dynamic_param_layout.count():
            item = self.dynamic_param_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        for group_info in cfg["ui_groups"]:
            grp = QGroupBox(group_info["title"])
            form = QFormLayout()
            for p in group_info["params"]:
                sp = QDoubleSpinBox()
                sp.setRange(p["min"], p["max"])
                sp.setSingleStep(p["step"])
                sp.setValue(p["val"])
                form.addRow(p["label"], sp)
                self.dynamic_spinboxes[p["id"]] = sp
            grp.setLayout(form)
            self.dynamic_param_layout.addWidget(grp)

        self.update_region()

    def process_data_matrix(self, matrix):
        self.raw_matrix = matrix
        self.switch_dataset()

    def load_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "选择数据文件", "", "Text Files (*.txt *.dat *.csv);;All Files (*)")
        if file_path:
            try:
                data = np.loadtxt(file_path)
                self.process_data_matrix(data)
            except Exception as e:
                QMessageBox.critical(self, "读取错误", f"文件解析失败: {str(e)}")

    def load_from_clipboard(self):
        clipboard = QApplication.clipboard().text().strip()
        if clipboard:
            try:
                data = np.loadtxt(io.StringIO(clipboard))
                self.process_data_matrix(data)
            except Exception as e:
                QMessageBox.critical(self, "解析错误", f"剪贴板格式不正确: {str(e)}")

    def switch_dataset(self):
        if self.raw_matrix is None: return
        mode = self.combo_dataset.currentIndex()
        if mode == 0:
            x, y = self.raw_matrix[:, 0], self.raw_matrix[:, 1]
        else:
            if self.raw_matrix.shape[1] < 4: return
            x, y = self.raw_matrix[:, 2], self.raw_matrix[:, 3]

        sort_idx = np.argsort(x)[::-1]
        self.raw_x, self.raw_y = x[sort_idx], y[sort_idx]
        self.update_region()

    def update_region(self):
        if self.raw_x is None: return
        min_be, max_be = self.spin_range_min.value(), self.spin_range_max.value()
        mask = (self.raw_x >= min_be) & (self.raw_x <= max_be)
        self.fit_x, self.fit_y = self.raw_x[mask], self.raw_y[mask]

        if len(self.fit_x) > 5:
            win = self.spin_bg_window.value()
            off = self.spin_bg_offset.value()
            self.fit_bg = compute_iterative_shirley_bg(self.fit_x, self.fit_y, window=win, bg_offset=off)
            self.plot_preview()

    def plot_preview(self):
        self.ax.clear()
        self.ax.plot(self.fit_x, self.fit_y, color='#888888', linewidth=1.0, alpha=0.7, label='Raw Data')
        self.ax.plot(self.fit_x, self.fit_bg, color='#f59e0b', linestyle='-', linewidth=2.0, label='Iterative Shirley BG')
        self.ax.set_xlabel('Binding Energy (eV)', fontsize=12, fontweight='bold')
        self.ax.set_ylabel('Intensity (a.u.)', fontsize=12, fontweight='bold')
        self.ax.invert_xaxis()
        self.ax.set_yticks([])
        self.ax.legend(frameon=False)
        self.canvas.draw()

    def run_fit(self):
        if self.fit_x is None or len(self.fit_x) < 10: return

        elem_name = self.combo_element.currentText()
        if elem_name not in ELEMENT_DATABASE: return

        cfg = ELEMENT_DATABASE[elem_name]
        y_net = np.maximum(self.fit_y - self.fit_bg, 0)
        max_y = np.max(y_net)

        param_dict = {p_id: sp.value() for p_id, sp in self.dynamic_spinboxes.items()}

        try:
            p0, bounds_lower, bounds_upper = cfg["fit_bounds"](max_y, param_dict)
            popt, _ = curve_fit(cfg["model_func"], self.fit_x, y_net, p0=p0, bounds=(bounds_lower, bounds_upper))

            y_total, peaks_plot, labels_info, report_str, exp_headers, exp_columns = cfg["postprocess_func"](
                self.fit_x, self.fit_y, self.fit_bg, popt
            )

            self.last_fit_export_data = {
                "headers": exp_headers,
                "columns": exp_columns
            }

            self.ax.clear()
            self.ax.plot(self.fit_x, self.fit_y, color='#94a3b8', linewidth=1.2, zorder=1, label='Raw Data')
            self.ax.plot(self.fit_x, self.fit_bg, color='#eab308', linewidth=1.5, zorder=2, label='Shirley BG')
            self.ax.plot(self.fit_x, y_total, color='#0f766e', linewidth=2.0, zorder=3, label='Total Fit')

            for y_peak_abs, edge_c, fill_c in peaks_plot:
                self.ax.plot(self.fit_x, y_peak_abs, color=edge_c, linewidth=1.0, zorder=4)
                self.ax.fill_between(self.fit_x, self.fit_bg, y_peak_abs, color=fill_c, alpha=0.5, zorder=3)

            for pos_x, top_y, text_label, col in labels_info:
                self.ax.text(pos_x, top_y + max_y * 0.04, text_label, color=col, fontsize=10, ha='center', fontweight='bold')

            self.ax.set_xlabel('Binding Energy (eV)', fontsize=12, fontweight='bold')
            self.ax.set_ylabel('Intensity (a.u.)', fontsize=12, fontweight='bold')
            self.ax.invert_xaxis()
            self.ax.set_yticks([])
            
            for spine in self.ax.spines.values():
                spine.set_linewidth(1.5)

            self.figure.tight_layout()
            self.canvas.draw()
            self.result_text.setText(report_str)

        except Exception as e:
            QMessageBox.critical(self, "拟合未收敛", f"优化未收敛，请检查数据或调整参数初值。\n错误详情: {str(e)}")

    def export_data(self):
        if self.last_fit_export_data is None:
            QMessageBox.warning(self, "未拟合", "请先点击【开始高精度拟合】计算出结果后再导出数据！")
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self, "导出拟合数据矩阵", "", "CSV 逗号分隔文件 (*.csv);;TXT 制表符分隔文本 (*.txt);;All Files (*)"
        )
        if not file_path:
            return

        try:
            headers = self.last_fit_export_data["headers"]
            columns = self.last_fit_export_data["columns"]
            data_matrix = np.column_stack(columns)

            is_csv = file_path.lower().endswith(".csv") or ("*.csv" in selected_filter and not file_path.lower().endswith(".txt"))
            if is_csv and not file_path.lower().endswith(".csv"):
                file_path += ".csv"
            elif not is_csv and not file_path.lower().endswith(".txt"):
                file_path += ".txt"

            delimiter = "," if is_csv else "\t"
            header_str = delimiter.join(headers)

            np.savetxt(
                file_path, data_matrix,
                delimiter=delimiter, header=header_str, comments='', fmt='%.4f'
            )

            QMessageBox.information(
                self, "导出成功", 
                f"拟合数据矩阵（包含完整基线背底）已成功导出！\n\n文件格式: {'CSV (Excel)' if is_csv else 'TXT (Origin)'}\n保存路径: {file_path}"
            )

        except Exception as e:
            QMessageBox.critical(self, "导出失败", f"写入文件时发生错误: {str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = XPSFitterApp()
    window.show()
    sys.exit(app.exec())