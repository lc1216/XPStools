"""
auger_dialog.py - XPS 俄歇参数与修正俄歇参数 (Modified Auger Parameter) 分析计算器
理论依据:
1. 经典俄歇参数: α = KE(Auger) - KE(Photoelectron)
2. 修正俄歇参数: α' = α + hν = BE(Photoelectron) + KE(Auger)
   由于 α' 不依赖功函数校准且不受表面荷电效应影响，是区分 Cu0/Cu+, Zn0/Zn2+, Ag, Cd 等价态的终极判据。
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, QFormLayout,
    QLabel, QLineEdit, QDoubleSpinBox, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QTextEdit
)
from PyQt6.QtCore import Qt

from ui_theme import apply_theme

# 常见元素特征修正俄歇参数数据库 (α' / eV)
AUGER_REFERENCE_DATABASE = {
    "Cu (铜·Cu 2p3/2 & Cu LMM)": {
        "pe_be": 932.6,
        "auger_ke": 918.6,
        "states": [
            ("Cu0 (金属态)", "1851.2 ± 0.3", "Cu 2p3/2 与 Cu+ 重叠严重，α' 是鉴别金属 Cu 的金标准"),
            ("Cu+ (Cu2O / 亚铜)", "1849.2 ± 0.4", "相比金属态出现显著负向化学位移 (~2.0 eV)"),
            ("Cu2+ (CuO / 晶格)", "1851.5 ± 0.5", "伴随 Cu 2p 强烈震激卫星伴峰")
        ]
    },
    "Zn (锌·Zn 2p3/2 & Zn LMM)": {
        "pe_be": 1021.8,
        "auger_ke": 988.0,
        "states": [
            ("Zn0 (金属态)", "2009.8 ± 0.3", "Zn 2p3/2 位于 1021.5 eV"),
            ("Zn2+ (ZnO / 晶格)", "2008.5 ± 0.4", "相比金属态，α' 负移约 1.3 eV"),
            ("Zn2+ (ZnCl2 / 卤化物)", "2007.2 ± 0.4", "强电负性配位导致极低 α'")
        ]
    },
    "Ag (银·Ag 3d5/2 & Ag MNN)": {
        "pe_be": 368.2,
        "auger_ke": 357.9,
        "states": [
            ("Ag0 (金属态)", "726.1 ± 0.2", "金属态银的标准参数"),
            ("Ag+ (Ag2O / 氧化态)", "724.3 ± 0.3", "明显负向移动约 1.8 eV"),
            ("Ag2+ (AgO / 二价态)", "723.8 ± 0.4", "混合氧化物深度氧化态")
        ]
    },
    "Cd (镉·Cd 3d5/2 & Cd MNN)": {
        "pe_be": 405.0,
        "auger_ke": 383.5,
        "states": [
            ("Cd0 (金属态)", "788.5 ± 0.3", "Cd 单质金属态"),
            ("Cd2+ (CdS / 硫属化物)", "787.2 ± 0.4", "量子点及光电薄膜态"),
            ("Cd2+ (CdO / 氧化物)", "786.3 ± 0.4", "晶格完全配位态")
        ]
    },
    "Na (钠·Na 1s & Na KLL)": {
        "pe_be": 1071.5,
        "auger_ke": 989.5,
        "states": [
            ("Na0 (金属态)", "2063.2 ± 0.4", "高活性金属单质"),
            ("Na+ (NaCl / 卤化物)", "2061.0 ± 0.3", "典型离子晶格"),
            ("Na+ (Na2O / Na2CO3)", "2061.8 ± 0.4", "电池电解质及 SEI 钝化膜相")
        ]
    }
}


class AugerParameterDialog(QDialog):
    def __init__(self, current_be=None, parent=None):
        super().__init__(parent)
        from PyQt6.QtWidgets import QApplication
        apply_theme(QApplication.instance())      # 独立打开对话框时也要有主题（幂等）
        self.setWindowTitle("XPS 俄歇参数与修正俄歇参数 (α / α') 分析计算器")
        self.resize(760, 580)
        self.current_imported_be = current_be
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 1. 激发源与输入参数
        in_group = QGroupBox("1. 输入激发光子能量与峰位参数")
        in_layout = QFormLayout()

        self.combo_source = QComboBox()
        self.combo_source.addItem("Al Kα 单色化 X 射线源 (1486.60 eV)", 1486.60)
        self.combo_source.addItem("Mg Kα 双阳极 X 射线源 (1253.60 eV)", 1253.60)
        self.combo_source.currentIndexChanged.connect(self.recalculate)

        self.combo_presets = QComboBox()
        self.combo_presets.addItem("自定义元素与能级通道...")
        for k in AUGER_REFERENCE_DATABASE.keys():
            self.combo_presets.addItem(k)
        self.combo_presets.currentIndexChanged.connect(self.on_preset_selected)

        # 光电子结合能
        pe_box = QHBoxLayout()
        self.spin_pe_be = QDoubleSpinBox()
        self.spin_pe_be.setRange(0.0, 1500.0)
        self.spin_pe_be.setDecimals(2)
        self.spin_pe_be.setValue(self.current_imported_be if self.current_imported_be else 932.60)
        self.spin_pe_be.valueChanged.connect(self.recalculate)
        pe_box.addWidget(self.spin_pe_be)

        if self.current_imported_be:
            lbl_imported = QLabel(f"(已自当前拟合峰提取: {self.current_imported_be:.2f} eV)")
            lbl_imported.setProperty("class", "ok")
            pe_box.addWidget(lbl_imported)

        # 俄歇峰输入模式
        self.combo_auger_mode = QComboBox()
        self.combo_auger_mode.addItem("输入俄歇动能 KE (Auger Kinetic Energy)")
        self.combo_auger_mode.addItem("输入谱图表观结合能 BE (Apparent Binding Energy)")
        self.combo_auger_mode.currentIndexChanged.connect(self.recalculate)

        self.spin_auger_val = QDoubleSpinBox()
        self.spin_auger_val.setRange(0.0, 1500.0)
        self.spin_auger_val.setDecimals(2)
        self.spin_auger_val.setValue(918.60)
        self.spin_auger_val.valueChanged.connect(self.recalculate)

        in_layout.addRow("X 射线激发源:", self.combo_source)
        in_layout.addRow("快速载入预设体系:", self.combo_presets)
        in_layout.addRow("光电子结合能 BE(PE) (eV):", pe_box)
        in_layout.addRow("俄歇峰参数类型:", self.combo_auger_mode)
        in_layout.addRow("俄歇能级实测读数 (eV):", self.spin_auger_val)
        in_group.setLayout(in_layout)
        layout.addWidget(in_group)

        # 2. 计算结果看板
        res_group = QGroupBox("2. 俄歇参数精确计算输出")
        res_layout = QFormLayout()

        self.lbl_alpha_classic = QLabel("—")
        self.lbl_alpha_classic.setProperty("class", "metric")

        self.lbl_alpha_modified = QLabel("—")
        self.lbl_alpha_modified.setProperty("class", "metric-hero")

        res_layout.addRow("经典俄歇参数 α (KE_Auger - KE_PE):", self.lbl_alpha_classic)
        res_layout.addRow("修正俄歇参数 α' (BE_PE + KE_Auger):", self.lbl_alpha_modified)
        res_group.setLayout(res_layout)
        layout.addWidget(res_group)

        # 3. 标准文献对比数据库
        self.table_ref = QTableWidget()
        self.table_ref.setColumnCount(3)
        self.table_ref.setHorizontalHeaderLabels(["化学态 / 化合物", "标准文献 α' (eV)", "物理特征与价态判定依据"])
        self.table_ref.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table_ref.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table_ref.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table_ref)

        # 4. 底部操作栏
        btn_box = QHBoxLayout()
        self.btn_copy_report = QPushButton("复制俄歇分析结论至剪贴板")
        self.btn_copy_report.setProperty("class", "primary")
        self.btn_copy_report.clicked.connect(self.copy_result)

        btn_close = QPushButton("关闭")
        btn_close.clicked.connect(self.accept)
        btn_box.addWidget(self.btn_copy_report)
        btn_box.addWidget(btn_close)
        layout.addLayout(btn_box)

        self.recalculate()

    def on_preset_selected(self, index):
        key = self.combo_presets.currentText()
        if key in AUGER_REFERENCE_DATABASE:
            data = AUGER_REFERENCE_DATABASE[key]
            self.spin_pe_be.setValue(data["pe_be"])
            self.combo_auger_mode.setCurrentIndex(0)
            self.spin_auger_val.setValue(data["auger_ke"])
            self.update_ref_table(data["states"])
            self.recalculate()

    def update_ref_table(self, states):
        self.table_ref.setRowCount(len(states))
        for r, (state, alpha_val, desc) in enumerate(states):
            self.table_ref.setItem(r, 0, QTableWidgetItem(state))
            item_a = QTableWidgetItem(alpha_val)
            item_a.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_a.setForeground(Qt.GlobalColor.darkRed)
            self.table_ref.setItem(r, 1, item_a)
            self.table_ref.setItem(r, 2, QTableWidgetItem(desc))

    def recalculate(self):
        hv = float(self.combo_source.currentData())
        pe_be = float(self.spin_pe_be.value())
        pe_ke = hv - pe_be

        auger_input = float(self.spin_auger_val.value())
        if self.combo_auger_mode.currentIndex() == 0:
            auger_ke = auger_input
        else:
            auger_ke = hv - auger_input

        alpha_classic = auger_ke - pe_ke
        alpha_modified = pe_be + auger_ke

        self.lbl_alpha_classic.setText(f"{alpha_classic:.2f} eV")
        self.lbl_alpha_modified.setText(f"{alpha_modified:.2f} eV  (不受表面荷电影响)")

    def get_summary_text(self):
        return (
            f"【XPS 俄歇参数分析报告】\n"
            f"• 激发源: {self.combo_source.currentText()}\n"
            f"• 光电子结合能 BE(PE): {self.spin_pe_be.value():.2f} eV\n"
            f"• 经典俄歇参数 α: {self.lbl_alpha_classic.text()}\n"
            f"• 修正俄歇参数 α': {self.lbl_alpha_modified.text()}\n"
        )

    def copy_result(self):
        from PyQt6.QtWidgets import QApplication
        QApplication.clipboard().setText(self.get_summary_text())
        self.btn_copy_report.setText("✓ 已复制结论！")