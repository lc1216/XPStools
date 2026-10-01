# -*- coding: utf-8 -*-
"""主题层测试（Q2-A: 统一主题，消灭散落的硬编码样式）。

契约:
1. 调色板必须给全语义 token；
2. QSS 里的颜色只能来自调色板（不能再有游离字面量）；
3. 面板源码里不得再有硬编码色值或 inline setStyleSheet（改版前有 29 处 / 22 个色值）；
4. 主题能真正套到 QApplication 上，且谱图 rcParams 与界面同色系。
"""
import os
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import ui_theme  # noqa: E402
from ui_theme import PALETTE, SERIES, apply_theme, plot_style, repolish  # noqa: E402

HEX_RE = re.compile(r"#[0-9a-fA-F]{6}")
REQUIRED_TOKENS = ("bg", "surface", "border", "text", "text_muted",
                   "accent", "success", "warn", "danger", "on_accent")


def _qss_text():
    return ui_theme._qss()


# --------------------------------------------------------------------------
# 1. 调色板与 QSS
# --------------------------------------------------------------------------
def test_palette_defines_required_semantic_tokens():
    missing = [t for t in REQUIRED_TOKENS if t not in PALETTE]
    assert not missing, f"调色板缺少语义 token: {missing}"
    bad = [k for k, v in PALETTE.items() if not HEX_RE.fullmatch(str(v))]
    assert not bad, f"调色板取值必须是 #rrggbb: {bad}"


def test_qss_colors_all_come_from_the_palette():
    allowed = {v.lower() for v in PALETTE.values()} | {v.lower() for v in SERIES.values()}
    literals = {c.lower() for c in HEX_RE.findall(_qss_text())}
    stray = sorted(literals - allowed)
    assert not stray, f"QSS 里出现调色板之外的色值（应从 PALETTE 取）: {stray}"


def test_qss_covers_the_widget_variants_used_by_the_app():
    qss = _qss_text()
    for selector in ('QGroupBox', 'QPushButton[class="primary"]', 'QPushButton[class="success"]',
                     'QPushButton[class="violet"]', 'QPushButton[class="warn"]',
                     'QPushButton[class="ghost"]', 'QPushButton[state="active"]',
                     'QDoubleSpinBox[locked="true"]', 'QLabel[class="banner"]',
                     'QScrollArea', 'QComboBox'):
        assert selector in qss, f"QSS 缺少选择器: {selector}"


# --------------------------------------------------------------------------
# 2. 面板不得再出现硬编码样式
# --------------------------------------------------------------------------
def test_panel_source_has_no_hardcoded_colors_or_inline_styles():
    panel = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "xps_ui_panel.py")
    src = open(panel, encoding="utf-8").read()
    literals = sorted(set(HEX_RE.findall(src)))
    assert not literals, f"xps_ui_panel.py 仍有硬编码色值: {literals}"
    assert "setStyleSheet" not in src, "xps_ui_panel.py 仍有 inline setStyleSheet"


def test_app_and_panel_apply_the_theme():
    app_src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "xps_app.py"), encoding="utf-8").read()
    assert "apply_theme(" in app_src, "主程序没有应用主题"


# --------------------------------------------------------------------------
# 3. 真的套得上，且谱图与界面同色
# --------------------------------------------------------------------------
def test_theme_applies_to_the_application():
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    apply_theme(app)
    sheet = app.styleSheet()
    assert sheet and PALETTE["accent"] in sheet
    assert "QPushButton" in sheet


def test_plot_style_matches_the_ui_palette():
    style = plot_style()
    assert style["figure.facecolor"] == PALETTE["surface"]
    assert style["axes.facecolor"] == PALETTE["surface"]
    assert style["text.color"] == PALETTE["text"]
    assert len(SERIES) >= 8, "谱图色板过少"


def test_repolish_is_safe_on_a_real_widget():
    from PyQt6.QtWidgets import QApplication, QLabel
    app = QApplication.instance() or QApplication([])
    lbl = QLabel("x")
    lbl.setProperty("class", "title")
    repolish(lbl)          # 不应抛异常
    lbl.deleteLater()


def test_dialogs_have_no_hardcoded_colors_or_inline_styles():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("periodic_table_dialog.py", "auger_dialog.py"):
        src = open(os.path.join(root, name), encoding="utf-8").read()
        literals = sorted(set(HEX_RE.findall(src)))
        assert not literals, f"{name} 仍有硬编码色值: {literals}"
        assert "setStyleSheet" not in src, f"{name} 仍有 inline setStyleSheet"


def test_qss_covers_dialog_variants():
    qss = _qss_text()
    for selector in ('QLabel[class="dlg-title"]', 'QCheckBox[class="species"]',
                     'QPushButton[class="tile-on"]', 'QPushButton[class="tile-off"]',
                     'QLabel[class="tile-ph"]', 'QLabel[class="note"]',
                     'QPushButton[class="subtle"]', 'QPushButton[class="teal"]',
                     'QLabel[class="metric"]', 'QLabel[class="metric-hero"]',
                     'QScrollArea[class="plain"]'):
        assert selector in qss, f"QSS 缺少对话框选择器: {selector}"


# --------------------------------------------------------------------------
# 4. 对话框: 构建冒烟 + 主题 class 真的套上了
# --------------------------------------------------------------------------
def _qapp():
    from PyQt6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def test_periodic_table_dialog_builds_and_tiles_are_themed():
    from PyQt6.QtWidgets import QPushButton
    from periodic_table_dialog import PeriodicTableDialog
    app = _qapp()
    dlg = PeriodicTableDialog({"Fe": ["Fe2+_main"]})
    try:
        classes = {b.property("class") for b in dlg.findChildren(QPushButton)}
        assert "tile-on" in classes, f"已收录元素按钮没有主题 class: {classes}"
        assert "tile-off" in classes, "未收录元素按钮应有 tile-off class"
        assert dlg.get_result() == {"Fe": ["Fe2+_main"]}
    finally:
        dlg.close()


def test_auger_dialog_builds_recalculates_and_copies():
    from auger_dialog import AugerParameterDialog
    app = _qapp()
    dlg = AugerParameterDialog(current_be=932.6)
    try:
        dlg.combo_presets.setCurrentIndex(1)          # 载入一个预设体系
        dlg.recalculate()
        text = dlg.get_summary_text()
        assert "俄歇参数" in text and "α" in text
        assert "eV" in text
        assert dlg.lbl_alpha_modified.text(), "修正俄歇参数没有输出"
    finally:
        dlg.close()


# --------------------------------------------------------------------------
# 无 pytest 时的直跑入口
# --------------------------------------------------------------------------
if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items())
             if n.startswith("test_") and callable(f)]
    failed = []
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except Exception as exc:                      # noqa: BLE001
            failed.append(name)
            first = (str(exc).splitlines() or [""])[0]
            print(f"FAIL  {name}: {type(exc).__name__}: {first}")
    print(f"\n{len(tests) - len(failed)}/{len(tests)} passed")
    if failed:
        print("failed:", ", ".join(failed))
    sys.exit(1 if failed else 0)
