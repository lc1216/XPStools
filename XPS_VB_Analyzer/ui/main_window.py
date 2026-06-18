import os
import numpy as np
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QFileDialog, QLabel, QDoubleSpinBox, 
                             QGroupBox, QFormLayout, QTextEdit, QMessageBox)
from core.data_loader import load_xps_txt, calculate_vbm_residual, generate_fit_line_data
from ui.canvas import MplCanvas

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("XPS Valence Band Analyzer (With Export)")
        self.resize(1050, 700)
        
        # 核心数据缓存
        self.be = None
        self.intensity = None
        
        # 拟合结果缓存（用于导出）
        self.vbm = None
        self.k = None
        self.b = None
        self.fit_range = None
        
        self.init_ui()
        
    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        
        # ================= 左侧控制面板 =================
        control_panel = QWidget()
        control_panel.setFixedWidth(320)
        control_layout = QVBoxLayout(control_panel)
        
        # 1. 数据导入模块
        file_box = QGroupBox("1. Data Import")
        file_layout = QVBoxLayout(file_box)
        self.btn_import = QPushButton("Load XPS TXT File")
        self.btn_import.clicked.connect(self.import_data)
        self.lbl_status = QLabel("Status: No file loaded")
        self.lbl_status.setWordWrap(True)
        file_layout.addWidget(self.btn_import)
        file_layout.addWidget(self.lbl_status)
        control_layout.addWidget(file_box)
        
        # 2. 残差拟合参数设置
        analysis_box = QGroupBox("2. Residual Fitting Settings")
        analysis_layout = QFormLayout(analysis_box)
        self.spin_width = QDoubleSpinBox()
        self.spin_width.setRange(0.2, 4.0)
        self.spin_width.setSingleStep(0.1)
        self.spin_width.setValue(1.0) 
        analysis_layout.addRow(QLabel("Fit Window Width (eV):"), self.spin_width)
        
        self.btn_analyze = QPushButton("Auto Calculate VBM")
        self.btn_analyze.clicked.connect(self.analyze_vbm)
        self.btn_analyze.setEnabled(False)
        analysis_layout.addWidget(self.btn_analyze)
        control_layout.addWidget(analysis_box)
        
        # 3. 数据导出模块 (新增强调)
        export_box = QGroupBox("3. Data Export")
        export_layout = QVBoxLayout(export_box)
        self.btn_export = QPushButton("Export Results & Fit Line")
        self.btn_export.clicked.connect(self.export_data)
        self.btn_export.setEnabled(False)  # 只有拟合完成后才能点击
        export_layout.addWidget(self.btn_export)
        control_layout.addWidget(export_box)
        
        # 4. 文本结果输出栏
        result_box = QGroupBox("4. Analysis Results")
        result_layout = QVBoxLayout(result_box)
        self.txt_results = QTextEdit()
        self.txt_results.setReadOnly(True)
        result_layout.addWidget(self.txt_results)
        control_layout.addWidget(result_box)
        
        control_layout.addStretch()
        
        # ================= 右侧绘图预览区 =================
        self.canvas = MplCanvas(self, width=7, height=6, dpi=100)
        
        main_layout.addWidget(control_panel)
        main_layout.addWidget(self.canvas, stretch=1)

    def import_data(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open XPS Data", "", "Text Files (*.txt);;All Files (*)")
        if file_path:
            try:
                self.be, self.intensity = load_xps_txt(file_path)
                filename = os.path.basename(file_path)
                self.lbl_status.setText(f"Loaded: {filename}")
                self.txt_results.append(f"Successfully loaded: {filename}\nPoints: {len(self.be)}")
                
                # 重置拟合状态
                self.btn_export.setEnabled(False)
                self.canvas.plot_data(self.be, self.intensity)
                self.btn_analyze.setEnabled(True)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load file:\n{str(e)}")

    def analyze_vbm(self):
        if self.be is None or self.intensity is None:
            return
            
        fit_width = self.spin_width.value()
        
        # 执行残差驱动分析
        self.vbm, self.k, self.b, self.fit_range = calculate_vbm_residual(
            self.be, self.intensity, fit_width=fit_width, search_range=(1.0, 5.0)
        )
        
        if self.vbm is None:
            QMessageBox.warning(self, "Warning", "Could not find a stable linear region with minimal residual.")
            return
            
        fermi_level = 0.0
        evbm = self.vbm - fermi_level 
        
        # 更新画布
        vbm_info = (self.vbm, self.k, self.b, self.fit_range)
        self.canvas.plot_data(self.be, self.intensity, vbm_info)
        
        # 计算残差
        fit_mask = (self.be >= min(self.fit_range)) & (self.be <= max(self.fit_range))
        actual_y = self.intensity[fit_mask]
        pred_y = self.k * self.be[fit_mask] + self.b
        ssr = np.sum((actual_y - pred_y) ** 2)
        
        # 打印结果并激活导出按钮
        self.txt_results.append("====== Minimal Residual Analysis ======")
        self.txt_results.append(f"Optimized Fit Range: {self.fit_range[0]:.2f} to {self.fit_range[1]:.2f} eV")
        self.txt_results.append(f"Valence Band Maximum (VBM): {self.vbm:.3f} eV")
        self.txt_results.append(f"E_f - VBM (Energy Gap): {evbm:.3f} eV")
        self.txt_results.append(f"Fitting Residual (SSR): {ssr:.2e}")
        self.txt_results.append("=======================================\n")
        
        self.btn_export.setEnabled(True)

    def export_data(self):
        """
        导出原始数据与拟合直线数据至同一个txt文件中
        """
        if self.be is None or self.vbm is None:
            return
            
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Exported Data", "XPS_Fit_Results.txt", "Text Files (*.txt)")
        
        if file_path:
            try:
                # 1. 生成对应的切线数据
                fit_line_intensity = generate_fit_line_data(self.be, self.vbm, self.k, self.b, self.fit_range)
                
                # 2. 写入文本文件，带有一行清晰的 Header
                with open(file_path, 'w', encoding='utf-8') as f:
                    # 写入科学元数据信息头，方便追溯
                    f.write("# XPS Valence Band Fitting Results Export\n")
                    f.write(f"# Calculated VBM (eV): {self.vbm:.4f}\n")
                    f.write(f"# Linear Fit Slope (k): {self.k:.4f}\n")
                    f.write(f"# Linear Fit Intercept (b): {self.b:.4f}\n")
                    f.write(f"# Fit Range (eV): {self.fit_range[0]:.2f} to {self.fit_range[1]:.2f}\n")
                    f.write("# --------------------------------------------------\n")
                    f.write("Binding_Energy(eV)\tRaw_Intensity\tFit_Line_BE(eV)\tFit_Line_Intensity\n")
                    
                    # 逐行输出
                    for i in range(len(self.be)):
                        be_val = self.be[i]
                        raw_int = self.intensity[i]
                        fit_int = fit_line_intensity[i]
                        
                        if np.isnan(fit_int):
                            # 如果不在切线范围内，切线列打印为 NaN 或 空白（Origin能自动识别断线）
                            f.write(f"{be_val:.4f}\t{raw_int:.2f}\t{be_val:.4f}\tNaN\n")
                        else:
                            f.write(f"{be_val:.4f}\t{raw_int:.2f}\t{be_val:.4f}\t{fit_int:.2f}\n")
                            
                QMessageBox.information(self, "Success", f"Data successfully exported to:\n{file_path}")
                self.txt_results.append(f" exported data to {os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export data:\n{str(e)}")