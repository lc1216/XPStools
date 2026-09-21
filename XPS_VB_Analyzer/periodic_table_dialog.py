"""
periodic_table_dialog.py - XPS 元素周期表组分选择与化学态配置模块 (全 118 元素·含镧系/锕系·支持一键全选)
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox,
    QCheckBox, QPushButton, QLabel, QMessageBox, QScrollArea, QWidget
)
from PyQt6.QtCore import Qt

from xps_database import ALL_ELEMENT_MODULES


class SpeciesSelectionDialog(QDialog):
    def __init__(self, elem_symbol, elem_module, currently_selected_keys, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"配置【{elem_symbol}】({elem_module.ELEMENT_NAME}) 拟合矩阵")
        # 扩展尺寸以支持 5 列双排 10 峰排布
        self.resize(880, 360)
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

        # 快捷全选/反选栏
        quick_layout = QHBoxLayout()
        btn_select_all = QPushButton("✔ 全选所有子峰 (经典模型)")
        btn_select_all.setStyleSheet("font-size: 11px; padding: 4px 10px; background-color: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 3px;")
        btn_select_all.clicked.connect(self.select_all)

        btn_deselect_all = QPushButton("✖ 取消全选")
        btn_deselect_all.setStyleSheet("font-size: 11px; padding: 4px 10px; background-color: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 3px;")
        btn_deselect_all.clicked.connect(self.deselect_all)

        quick_layout.addWidget(btn_select_all)
        quick_layout.addWidget(btn_deselect_all)
        quick_layout.addStretch()
        layout.addLayout(quick_layout)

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

    def select_all(self):
        for cb in self.checkboxes.values():
            cb.setChecked(True)

    def deselect_all(self):
        for cb in self.checkboxes.values():
            cb.setChecked(False)

    def on_single_confirm(self):
        self.replace_mode = True
        self.accept()

    def on_append_confirm(self):
        self.replace_mode = False
        self.accept()

    def get_selected_species(self):
        return [k for k, cb in self.checkboxes.items() if cb.isChecked()]


class PeriodicTableDialog(QDialog):
    PTABLE_LAYOUT = [
        ("H", 1, 1), ("He", 1, 18),
        ("Li", 2, 1), ("Be", 2, 2), ("B", 2, 13), ("C", 2, 14), ("N", 2, 15), ("O", 2, 16), ("F", 2, 17), ("Ne", 2, 18),
        ("Na", 3, 1), ("Mg", 3, 2), ("Al", 3, 13), ("Si", 3, 14), ("P", 3, 15), ("S", 3, 16), ("Cl", 3, 17), ("Ar", 3, 18),
        ("K", 4, 1), ("Ca", 4, 2), ("Sc", 4, 3), ("Ti", 4, 4), ("V", 4, 5), ("Cr", 4, 6), ("Mn", 4, 7), ("Fe", 4, 8),
        ("Co", 4, 9), ("Ni", 4, 10), ("Cu", 4, 11), ("Zn", 4, 12), ("Ga", 4, 13), ("Ge", 4, 14), ("As", 4, 15), ("Se", 4, 16), ("Br", 4, 17), ("Kr", 4, 18),
        ("Rb", 5, 1), ("Sr", 5, 2), ("Y", 5, 3), ("Zr", 5, 4), ("Nb", 5, 5), ("Mo", 5, 6), ("Tc", 5, 7), ("Ru", 5, 8),
        ("Rh", 5, 9), ("Pd", 5, 10), ("Ag", 5, 11), ("Cd", 5, 12), ("In", 5, 13), ("Sn", 5, 14), ("Sb", 5, 15), ("Te", 5, 16), ("I", 5, 17), ("Xe", 5, 18),
        ("Cs", 6, 1), ("Ba", 6, 2), ("57-71\nLa-Lu", 6, 3), ("Hf", 6, 4), ("Ta", 6, 5), ("W", 6, 6), ("Re", 6, 7), ("Os", 6, 8),
        ("Ir", 6, 9), ("Pt", 6, 10), ("Au", 6, 11), ("Hg", 6, 12), ("Tl", 6, 13), ("Pb", 6, 14), ("Bi", 6, 15), ("Po", 6, 16), ("At", 6, 17), ("Rn", 6, 18),
        ("Fr", 7, 1), ("Ra", 7, 2), ("89-103\nAc-Lr", 7, 3), ("Rf", 7, 4), ("Db", 7, 5), ("Sg", 7, 6), ("Bh", 7, 7), ("Hs", 7, 8),
        ("Mt", 7, 9), ("Ds", 7, 10), ("Rg", 7, 11), ("Cn", 7, 12), ("Nh", 7, 13), ("Fl", 7, 14), ("Mc", 7, 15), ("Lv", 7, 16), ("Ts", 7, 17), ("Og", 7, 18),
        ("La", 9, 4), ("Ce", 9, 5), ("Pr", 9, 6), ("Nd", 9, 7), ("Pm", 9, 8), ("Sm", 9, 9), ("Eu", 9, 10),
        ("Gd", 9, 11), ("Tb", 9, 12), ("Dy", 9, 13), ("Ho", 9, 14), ("Er", 9, 15), ("Tm", 9, 16), ("Yb", 9, 17), ("Lu", 9, 18),
        ("Ac", 10, 4), ("Th", 10, 5), ("Pa", 10, 6), ("U", 10, 7), ("Np", 10, 8), ("Pu", 10, 9), ("Am", 10, 10),
        ("Cm", 10, 11), ("Bk", 10, 12), ("Cf", 10, 13), ("Es", 10, 14), ("Fm", 10, 15), ("Md", 10, 16), ("No", 10, 17), ("Lr", 10, 18)
    ]

    def __init__(self, current_selection, parent=None):
        super().__init__(parent)
        self.setWindowTitle("XPS 元素周期表组分配置器 (全 118 元素)")
        self.resize(1020, 650)
        self.selected_dict = {elem: list(keys) for elem, keys in current_selection.items()}

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(12, 12, 12, 12)

        pt_group = QGroupBox("元素周期表 (高亮深蓝元素已录入物理规范，点击即可配置化学态)")
        pt_layout = QGridLayout()
        pt_layout.setSpacing(3)
        pt_layout.setContentsMargins(8, 12, 8, 8)

        lbl_la = QLabel("镧系 (La-Lu)*")
        lbl_la.setStyleSheet("font-size: 11px; font-weight: bold; color: #0369a1; text-align: right;")
        lbl_la.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        pt_layout.addWidget(lbl_la, 9, 1, 1, 3)

        lbl_ac = QLabel("锕系 (Ac-Lr)**")
        lbl_ac.setStyleSheet("font-size: 11px; font-weight: bold; color: #0369a1; text-align: right;")
        lbl_ac.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        pt_layout.addWidget(lbl_ac, 10, 1, 1, 3)

        for sym, r, c in self.PTABLE_LAYOUT:
            if "La-Lu" in sym or "Ac-Lr" in sym:
                lbl_holder = QLabel(sym)
                lbl_holder.setFixedSize(46, 32)
                lbl_holder.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lbl_holder.setStyleSheet("background-color: #e0f2fe; color: #0284c7; font-size: 10px; font-weight: bold; border-radius: 3px; border: 1px dashed #38bdf8;")
                pt_layout.addWidget(lbl_holder, r, c)
                continue

            btn = QPushButton(sym)
            btn.setFixedSize(46, 32)
            if sym in ALL_ELEMENT_MODULES:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #0284c7; color: white; font-weight: bold; 
                        border-radius: 3px; font-size: 12px; border: 1px solid #0369a1;
                    }
                    QPushButton:hover { background-color: #0369a1; }
                """)
                btn.clicked.connect(lambda checked, s=sym: self.on_element_click(s))
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #f8fafc; color: #94a3b8; 
                        border-radius: 3px; font-size: 11px; border: 1px solid #e2e8f0;
                    }
                    QPushButton:hover { background-color: #e2e8f0; color: #475569; }
                """)
                btn.clicked.connect(lambda checked, s=sym: QMessageBox.information(self, "提示", f"元素【{s}】物理分峰规范正在收录中！"))
            pt_layout.addWidget(btn, r, c)

        pt_group.setLayout(pt_layout)
        main_layout.addWidget(pt_group)

        sel_group = QGroupBox("已选择拟合组分")
        sel_group.setFixedHeight(85)
        sel_layout = QVBoxLayout()
        sel_layout.setContentsMargins(6, 4, 6, 6)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("border: none; background: transparent;")

        self.lbl_selected = QLabel()
        self.lbl_selected.setStyleSheet("font-size: 12px; color: #0f172a; padding: 4px; background-color: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px;")
        self.lbl_selected.setWordWrap(True)
        scroll_area.setWidget(self.lbl_selected)

        sel_layout.addWidget(scroll_area)
        sel_group.setLayout(sel_layout)
        main_layout.addWidget(sel_group)

        ctrl_layout = QHBoxLayout()
        btn_clear = QPushButton("清空所选")
        btn_clear.setStyleSheet("font-size: 12px; padding: 6px 14px;")
        btn_clear.clicked.connect(self.clear_selection)

        btn_apply = QPushButton("✔ 确认导入所选组分到拟合系统 (OK)")
        btn_apply.setStyleSheet("background-color: #059669; color: white; font-weight: bold; font-size: 13px; padding: 7px 20px; border-radius: 4px;")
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
            self.lbl_selected.setText("<span style='color: #94a3b8;'>当前未选择任何组分，请点击上方深蓝高亮元素进行配置</span>")
            return

        text_parts = []
        for sym, keys in self.selected_dict.items():
            mod = ALL_ELEMENT_MODULES[sym]
            names = [mod.SPECIES_DEFINITIONS[k]["name"] for k in keys if k in mod.SPECIES_DEFINITIONS]
            text_parts.append(f"<b>【{sym}】</b> {', '.join(names)}")
        self.lbl_selected.setText(" &nbsp;|&nbsp; ".join(text_parts))

    def get_result(self):
        return self.selected_dict