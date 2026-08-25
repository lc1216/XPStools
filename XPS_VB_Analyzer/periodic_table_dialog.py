"""
periodic_table_dialog.py - XPS 元素周期表组分选择与化学态配置模块
放置于 xps_app.py 同级目录，负责周期表 UI 交互、化学态多选矩阵以及多元素联合配置。
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox,
    QCheckBox, QPushButton, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt

# 从底层数据库中导入已录入规范的元素字典
from xps_database import ALL_ELEMENT_MODULES


# ==============================================================================
# 1. 单元素具体化学态矩阵网格多选弹窗
# ==============================================================================
class SpeciesSelectionDialog(QDialog):
    def __init__(self, elem_symbol, elem_module, currently_selected_keys, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"配置【{elem_symbol}】({elem_module.ELEMENT_NAME}) 拟合矩阵")
        self.resize(620, 320)
        self.elem_symbol = elem_symbol
        self.elem_module = elem_module
        self.checkboxes = {}
        self.replace_mode = False

        layout = QVBoxLayout(self)
        title_lbl = QLabel(f"<b>请勾选参与拟合的【{elem_symbol}】分峰类型 (支持矩阵自由多选与任意组合)：</b>")
        title_lbl.setStyleSheet("font-size: 13px; color: #0284c7; margin-bottom: 6px;")
        layout.addWidget(title_lbl)

        group = QGroupBox("可选化学态 / 分峰矩阵")
        grid_layout = QGridLayout()
        grid_layout.setHorizontalSpacing(14)
        grid_layout.setVerticalSpacing(10)

        for key, spec in elem_module.SPECIES_DEFINITIONS.items():
            cb = QCheckBox(spec["name"])
            cb.setStyleSheet("font-size: 12px; font-weight: bold; padding: 2px;")
            if key in currently_selected_keys:
                cb.setChecked(True)
            row, col = spec.get("grid_pos", (0, 0))
            grid_layout.addWidget(cb, row, col)
            self.checkboxes[key] = cb

        group.setLayout(grid_layout)
        layout.addWidget(group)

        btn_layout = QHBoxLayout()
        btn_single = QPushButton("仅分析此元素 (单选替换)")
        btn_single.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 7px 12px; border-radius: 4px;")
        btn_single.clicked.connect(self.on_single_confirm)

        btn_append = QPushButton("追加到当前组合 (多元素联合)")
        btn_append.setStyleSheet("background-color: #0d9488; color: white; font-weight: bold; padding: 7px 12px; border-radius: 4px;")
        btn_append.clicked.connect(self.on_append_confirm)

        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_append)
        btn_layout.addWidget(btn_single)
        layout.addLayout(btn_layout)

    def on_single_confirm(self):
        self.replace_mode = True
        self.accept()

    def on_append_confirm(self):
        self.replace_mode = False
        self.accept()

    def get_selected_species(self):
        return [k for k, cb in self.checkboxes.items() if cb.isChecked()]


# ==============================================================================
# 2. 交互式元素周期表对话框
# ==============================================================================
class PeriodicTableDialog(QDialog):
    PTABLE_LAYOUT = [
        ("H", 1, 1), ("He", 1, 18),
        ("Li", 2, 1), ("Be", 2, 2), ("B", 2, 13), ("C", 2, 14), ("N", 2, 15), ("O", 2, 16), ("F", 2, 17), ("Ne", 2, 18),
        ("Na", 3, 1), ("Mg", 3, 2), ("Al", 3, 13), ("Si", 3, 14), ("P", 3, 15), ("S", 3, 16), ("Cl", 3, 17), ("Ar", 3, 18),
        ("K", 4, 1), ("Ca", 4, 2), ("Sc", 4, 3), ("Ti", 4, 4), ("V", 4, 5), ("Cr", 4, 6), ("Mn", 4, 7), ("Fe", 4, 8),
        ("Co", 4, 9), ("Ni", 4, 10), ("Cu", 4, 11), ("Zn", 4, 12), ("Ga", 4, 13), ("Ge", 4, 14), ("As", 4, 15), ("Se", 4, 16), ("Br", 4, 17), ("Kr", 4, 18),
        ("Rb", 5, 1), ("Sr", 5, 2), ("Y", 5, 3), ("Zr", 5, 4), ("Nb", 5, 5), ("Mo", 5, 6), ("Tc", 5, 7), ("Ru", 5, 8),
        ("Rh", 5, 9), ("Pd", 5, 10), ("Ag", 5, 11), ("Cd", 5, 12), ("In", 5, 13), ("Sn", 5, 14), ("Sb", 5, 15), ("Te", 5, 16), ("I", 5, 17), ("Xe", 5, 18),
        ("Cs", 6, 1), ("Ba", 6, 2), ("Hf", 6, 4), ("Ta", 6, 5), ("W", 6, 6), ("Re", 6, 7), ("Os", 6, 8),
        ("Ir", 6, 9), ("Pt", 6, 10), ("Au", 6, 11), ("Hg", 6, 12), ("Tl", 6, 13), ("Pb", 6, 14), ("Bi", 6, 15)
    ]

    def __init__(self, current_selection, parent=None):
        super().__init__(parent)
        self.setWindowTitle("XPS 元素周期表组分配置器")
        self.resize(980, 680)
        self.selected_dict = {elem: list(keys) for elem, keys in current_selection.items()}

        main_layout = QVBoxLayout(self)

        pt_group = QGroupBox("元素周期表 (高亮蓝色元素已录入物理规范，点击配置化学态)")
        pt_layout = QGridLayout()
        pt_layout.setSpacing(4)

        for sym, r, c in self.PTABLE_LAYOUT:
            btn = QPushButton(sym)
            btn.setFixedSize(48, 38)
            if sym in ALL_ELEMENT_MODULES:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #0284c7; color: white; font-weight: bold; 
                        border-radius: 4px; font-size: 13px; border: 1px solid #0369a1;
                    }
                    QPushButton:hover { background-color: #0369a1; }
                """)
                btn.clicked.connect(lambda checked, s=sym: self.on_element_click(s))
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #f1f5f9; color: #94a3b8; 
                        border-radius: 4px; font-size: 12px; border: 1px solid #e2e8f0;
                    }
                """)
                btn.clicked.connect(lambda checked, s=sym: QMessageBox.information(self, "提示", f"元素【{s}】规范正在开发中！"))
            pt_layout.addWidget(btn, r, c)

        pt_group.setLayout(pt_layout)
        main_layout.addWidget(pt_group)

        sel_group = QGroupBox("已选择的 XPS 拟合组分列表 (横向追加展示)")
        sel_layout = QVBoxLayout()
        self.lbl_selected = QLabel()
        self.lbl_selected.setStyleSheet("font-size: 13px; color: #0f172a; padding: 8px; background-color: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px;")
        self.lbl_selected.setWordWrap(True)
        sel_layout.addWidget(self.lbl_selected)
        sel_group.setLayout(sel_layout)
        main_layout.addWidget(sel_group)

        ctrl_layout = QHBoxLayout()
        btn_clear = QPushButton("清空所选")
        btn_clear.clicked.connect(self.clear_selection)
        btn_apply = QPushButton("✔ 确认导入所选组分到拟合系统 (OK)")
        btn_apply.setStyleSheet("background-color: #059669; color: white; font-weight: bold; font-size: 13px; padding: 9px 18px; border-radius: 5px;")
        btn_apply.clicked.connect(self.accept)
        ctrl_layout.addWidget(btn_clear)
        ctrl_layout.addStretch()
        ctrl_layout.addWidget(btn_apply)
        main_layout.addLayout(ctrl_layout)

        self.update_display()

    def on_element_click(self, sym):
        mod = ALL_ELEMENT_MODULES[sym]
        current_keys = self.selected_dict.get(sym, [])
        dlg = SpeciesSelectionDialog(sym, mod, current_keys, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            chosen = dlg.get_selected_species()
            if dlg.replace_mode:
                self.selected_dict.clear()
            if chosen:
                self.selected_dict[sym] = chosen
            else:
                self.selected_dict.pop(sym, None)
            self.update_display()

    def clear_selection(self):
        self.selected_dict.clear()
        self.update_display()

    def update_display(self):
        if not self.selected_dict:
            self.lbl_selected.setText("<span style='color: #64748b;'>当前未选择任何组分，请点击上方高亮元素进行配置</span>")
            return

        text_parts = []
        for sym, keys in self.selected_dict.items():
            mod = ALL_ELEMENT_MODULES[sym]
            names = [mod.SPECIES_DEFINITIONS[k]["name"] for k in keys if k in mod.SPECIES_DEFINITIONS]
            text_parts.append(f"<b>【{sym}】</b> {', '.join(names)}")
        self.lbl_selected.setText(" &nbsp;|&nbsp; ".join(text_parts))

    def get_result(self):
        return self.selected_dict