"""
ui_theme.py - 统一主题层（调色板 + QSS + 谱图色板）

改版前的问题：面板里散落着 ~50 处 inline setStyleSheet、硬编码 hex 与 px 字号，
同一个蓝 #0284c7 同时被当作按钮底色、标签文字色与曲线颜色。改版后所有颜色只在本文件
定义一次，控件通过 `class` 动态属性引用（QSS 选择器），字号统一用 point 以便随 DPI 缩放。

约定:
    widget.setProperty("class", "<variant>")   # 变体类: primary / success / ...
    widget.setProperty("state", "active")      # 状态类: 用于可切换按钮
    repolish(widget)                            # 动态属性改变后必须重新应用样式
"""

PALETTE = {
    # 面与线
    "bg": "#eef2f7",
    "surface": "#ffffff",
    "surface_alt": "#f8fafc",
    "border": "#d7dee8",
    "border_strong": "#94a3b8",
    # 文字
    "text": "#1e293b",
    "text_muted": "#64748b",
    "text_faint": "#94a3b8",
    # 语义色
    "accent": "#0284c7",
    "accent_dark": "#0369a1",
    "accent_soft": "#e0f2fe",
    "success": "#059669",
    "success_dark": "#0f766e",
    "violet": "#7c3aed",
    "warn": "#f59e0b",
    "warn_text": "#b45309",
    "warn_soft": "#fef3c7",
    "warn_text_dark": "#92400e",
    "slate": "#475569",
    "active": "#ea580c",
    "ok_soft": "#f0fdf4",
    "ok_text": "#166534",
    "ok_border": "#bbf7d0",
    "info_border": "#bae6fd",
    "danger": "#dc2626",
    "teal": "#0d9488",
    # 前景/悬停等中性 token（避免 QSS 里出现游离字面量）
    "on_accent": "#ffffff",
    "ghost_hover": "#ccfbf1",
}

# 谱图配色（与界面同源；改版前这些值硬编码在绘图代码里）
SERIES = {
    "raw": "#94a3b8",
    "raw_full": "#0284c7",
    "background": "#eab308",
    "total": "#0f766e",
    "residual": "#0284c7",
    "residual_fill": "#38bdf8",
    "anchor": "#e11d48",
    "drag_pos": "#e11d48",
    "drag_fwhm": "#2563eb",
    "zero_line": "#94a3b8",
    "residual_zero": "#64748b",
    "badge_face": "#f8fafc",
    "badge_edge": "#cbd5e1",
    "grid": "#cbd5e1",
}

SPACE = {"xs": 4, "sm": 8, "md": 12, "lg": 16}
RADIUS = 6
FONT = {"small": 9, "body": 10, "title": 11, "hero": 12}


def _qss():
    p = PALETTE
    return f"""
QWidget {{
    background-color: {p['bg']};
    color: {p['text']};
    font-size: {FONT['body']}pt;
}}
QMainWindow, QDialog {{ background-color: {p['bg']}; }}

QGroupBox {{
    background-color: {p['surface']};
    border: 1px solid {p['border']};
    border-radius: {RADIUS}px;
    margin-top: 10px;
    padding: 8px 8px 6px 8px;
    font-weight: 600;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: {p['accent_dark']};
}}
QGroupBox[class="card"] {{
    border: 1px solid {p['border_strong']};
    background-color: {p['surface_alt']};
    margin-top: 10px;
}}

QLabel {{ background: transparent; }}
QLabel[class="title"] {{ font-size: {FONT['title']}pt; font-weight: 600; color: {p['success_dark']}; }}
QLabel[class="bold"] {{ font-weight: 600; }}
QLabel[class="field"] {{ font-size: {FONT['body']}pt; color: {p['text']}; }}
QLabel[class="muted"] {{ font-size: {FONT['small']}pt; color: {p['text_muted']}; }}
QLabel[class="accent"] {{ font-weight: 600; color: {p['accent_dark']}; }}
QLabel[class="warn"] {{ font-weight: 600; color: {p['warn_text']}; }}
QLabel[class="teal"] {{ font-size: {FONT['small']}pt; font-weight: 600; color: {p['success_dark']}; }}
QLabel[class="banner"] {{
    background-color: {p['ok_soft']};
    color: {p['ok_text']};
    border: 1px solid {p['ok_border']};
    border-radius: {RADIUS}px;
    padding: 4px 12px;
}}
QLabel[class="banner-idle"] {{
    background-color: {p['surface_alt']};
    color: {p['accent_dark']};
    border: 1px solid {p['info_border']};
    border-radius: {RADIUS}px;
    padding: 4px 12px;
}}

QPushButton {{
    background-color: {p['surface']};
    color: {p['text']};
    border: 1px solid {p['border']};
    border-radius: {RADIUS}px;
    padding: 5px 10px;
}}
QPushButton:hover {{ border-color: {p['accent']}; color: {p['accent_dark']}; }}
QPushButton:pressed {{ background-color: {p['accent_soft']}; }}
QPushButton:disabled {{ color: {p['text_faint']}; border-color: {p['border']}; background-color: {p['surface_alt']}; }}

QPushButton[class="primary"], QPushButton[class="primary-sm"], QPushButton[class="primary-lg"] {{
    background-color: {p['accent']}; color: {p['on_accent']}; border: none; font-weight: 600;
}}
QPushButton[class="primary"]:hover, QPushButton[class="primary-sm"]:hover,
QPushButton[class="primary-lg"]:hover {{ background-color: {p['accent_dark']}; color: {p['on_accent']}; }}
QPushButton[class="primary"]:disabled, QPushButton[class="primary-sm"]:disabled,
QPushButton[class="primary-lg"]:disabled {{ background-color: {p['border']}; color: {p['surface']}; }}

QPushButton[class="success"] {{ background-color: {p['success']}; color: {p['on_accent']}; border: none; font-weight: 600; }}
QPushButton[class="success"]:hover {{ background-color: {p['success_dark']}; color: {p['on_accent']}; }}
QPushButton[class="violet"] {{ background-color: {p['violet']}; color: {p['on_accent']}; border: none; font-weight: 600; }}
QPushButton[class="warn"] {{ background-color: {p['warn']}; color: {p['on_accent']}; border: none; font-weight: 600; }}
QPushButton[class="slate"] {{ background-color: {p['slate']}; color: {p['on_accent']}; border: none; font-weight: 600; }}
QPushButton[class="ghost"] {{
    background-color: {p['surface_alt']}; color: {p['success_dark']};
    border: 1px solid {p['ok_border']}; font-weight: 600;
}}
QPushButton[class="ghost"]:hover {{ background-color: {p['ghost_hover']}; }}
QPushButton[class="small"], QPushButton[class="primary-sm"],
QPushButton[class="slate-sm"] {{ padding: 3px 8px; font-size: {FONT['small']}pt; }}
QPushButton[class="primary-lg"] {{ padding: 9px; font-size: {FONT['hero']}pt; }}
QPushButton[class="slate-sm"] {{ background-color: {p['slate']}; color: {p['on_accent']}; border: none; font-weight: 600; }}
QPushButton[class="slate-sm"]:hover, QPushButton[class="slate"]:hover {{ background-color: {p['text']}; color: {p['on_accent']}; }}
QPushButton[state="active"] {{ background-color: {p['active']}; color: {p['on_accent']}; border: none; font-weight: 600; }}
QPushButton[state="active"]:hover {{ background-color: {p['warn_text_dark']}; color: {p['on_accent']}; }}

QDoubleSpinBox, QSpinBox, QLineEdit, QComboBox {{
    background-color: {p['surface']};
    border: 1px solid {p['border']};
    border-radius: {RADIUS}px;
    padding: 1px 6px;
    min-height: 20px;
}}
/* 隐藏原生上下箭头: 在无主题环境下会渲染成方块，且数值仍可用滚轮/键盘/输入修改 */
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button,
QSpinBox::up-button, QSpinBox::down-button {{ width: 0; border: none; }}
QDoubleSpinBox:focus, QSpinBox:focus, QLineEdit:focus, QComboBox:focus {{ border-color: {p['accent']}; }}
QDoubleSpinBox[locked="true"] {{
    background-color: {p['warn_soft']}; color: {p['warn_text_dark']}; font-weight: 600;
}}
QComboBox {{ padding-right: 18px; }}
QComboBox QAbstractItemView {{ background-color: {p['surface']}; border: 1px solid {p['border']}; }}

QCheckBox {{ spacing: 5px; color: {p['warn_text']}; font-size: {FONT['small']}pt; font-weight: 600; }}
QScrollArea {{ border: none; background: transparent; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QTextEdit {{
    background-color: {p['surface_alt']}; color: {p['text']};
    border: 1px solid {p['border']}; border-radius: {RADIUS}px; padding: 8px;
}}
QTextEdit[class="log-view"] {{ font-family: Consolas, "Courier New", "Microsoft YaHei"; font-size: {FONT['body']}pt; }}
QToolTip {{
    background-color: {p['text']}; color: {p['surface']};
    border: none; padding: 4px 6px; border-radius: 4px;
}}

/* ---- 对话框（周期表 / 俄歇计算器）---- */
QLabel[class="dlg-title"] {{ font-size: {FONT['title']}pt; font-weight: 600; color: {p['accent']}; }}
QLabel[class="muted-accent"] {{ font-size: {FONT['small']}pt; font-weight: 600; color: {p['accent_dark']}; }}
QLabel[class="ok"] {{ font-size: {FONT['small']}pt; font-weight: 600; color: {p['success']}; }}
QLabel[class="metric"] {{ font-size: 14px; font-weight: 700; color: {p['accent']}; }}
QLabel[class="metric-hero"] {{ font-size: 17px; font-weight: 700; color: {p['warn_text']}; }}
QLabel[class="note"] {{
    background-color: {p['surface_alt']}; color: {p['text']};
    border: 1px solid {p['border']}; border-radius: {RADIUS}px; padding: 4px 6px;
}}
QLabel[class="tile-ph"] {{
    background-color: {p['accent_soft']}; color: {p['accent']};
    font-size: {FONT['small']}pt; font-weight: 600;
    border: 1px dashed {p['info_border']}; border-radius: 3px;
}}
QCheckBox[class="species"] {{ font-size: {FONT['body']}pt; font-weight: 600; color: {p['text']}; padding: 2px; }}
QPushButton[class="subtle"] {{
    background-color: {p['surface_alt']}; color: {p['text_muted']};
    border: 1px solid {p['border']}; font-size: {FONT['small']}pt;
    padding: 4px 10px;
}}
QPushButton[class="teal"] {{ background-color: {p['teal']}; color: {p['on_accent']}; border: none; font-weight: 600; }}
QPushButton[class="teal"]:hover {{ background-color: {p['success_dark']}; color: {p['on_accent']}; }}
QPushButton[class="tile-on"] {{
    background-color: {p['accent']}; color: {p['on_accent']};
    border: 1px solid {p['accent_dark']}; border-radius: 3px; font-weight: 600;
}}
QPushButton[class="tile-on"]:hover {{ background-color: {p['accent_dark']}; }}
QPushButton[class="tile-off"] {{
    background-color: {p['surface_alt']}; color: {p['text_faint']};
    border: 1px solid {p['border']}; border-radius: 3px;
}}
QPushButton[class="tile-off"]:hover {{ background-color: {p['border']}; color: {p['slate']}; }}
QScrollArea[class="plain"] {{ border: none; background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {p['border_strong']}; border-radius: 5px; min-height: 24px; }}
QScrollBar::handle:vertical:hover {{ background: {p['text_muted']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
"""


def repolish(widget):
    """动态 property 变化后重新套用样式（Qt 不会自动刷新）。"""
    style = widget.style()
    style.unpolish(widget)
    style.polish(widget)
    widget.update()


def plot_style():
    """与 QSS 同色系的 matplotlib rcParams（谱图区不再与界面两套色）。"""
    return {
        "figure.facecolor": PALETTE["surface"],
        "axes.facecolor": PALETTE["surface"],
        "axes.edgecolor": PALETTE["border_strong"],
        "axes.labelcolor": PALETTE["text"],
        "axes.titlecolor": PALETTE["text"],
        "axes.grid": False,
        "grid.color": SERIES["grid"],
        "grid.alpha": 0.35,
        "xtick.color": PALETTE["text_muted"],
        "ytick.color": PALETTE["text_muted"],
        "text.color": PALETTE["text"],
        "legend.frameon": False,
        "font.size": FONT["body"],
        "axes.titlesize": FONT["title"],
        "axes.labelsize": FONT["title"],
        "xtick.labelsize": FONT["small"],
        "ytick.labelsize": FONT["small"],
        "figure.autolayout": False,
    }


def apply_theme(app):
    """把主题套到整个 QApplication 上（幂等）。"""
    import matplotlib as mpl
    if app is not None:
        app.setStyleSheet(_qss())
    mpl.rcParams.update(plot_style())
    return app


__all__ = ["PALETTE", "SERIES", "SPACE", "RADIUS", "FONT",
           "repolish", "plot_style", "apply_theme"]
