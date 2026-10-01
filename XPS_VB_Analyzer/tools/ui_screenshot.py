# -*- coding: utf-8 -*-
"""离屏渲染主窗口截图，用于 UI 改版的前后对比。

用法:
    python tools/ui_screenshot.py before
    python tools/ui_screenshot.py after

会在 docs/ui/ 下生成 <tag>_100.png 与 <tag>_150.png（QT_SCALE_FACTOR 分别为 1.0 / 1.5）。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("MPLBACKEND", "Agg")
# conda 版 PyQt6 自带 Qt 找不到字体目录，离屏渲染会全部变成方框；指向系统字体目录
os.environ.setdefault("QT_QPA_FONTDIR", os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"))

TAG = sys.argv[1] if len(sys.argv) > 1 else "shot"
DIALOG = sys.argv[2] if len(sys.argv) > 2 else ""
OUT_DIR = os.path.join(ROOT, "docs", "ui")


def _build_dialog_and_grab(path):
    os.environ["QT_SCALE_FACTOR"] = "1.0"
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])

    if DIALOG == "ptable":
        from periodic_table_dialog import PeriodicTableDialog
        dlg = PeriodicTableDialog({"Fe": ["Fe2+_main"], "O": ["O_metal_latt"]})
        dlg.resize(1020, 650)
    elif DIALOG == "auger":
        from auger_dialog import AugerParameterDialog
        dlg = AugerParameterDialog(current_be=932.6)
        dlg.combo_presets.setCurrentIndex(1)
        dlg.recalculate()
        dlg.resize(760, 580)
    else:
        raise SystemExit(f"未知对话框: {DIALOG!r} (可选 ptable / auger)")

    dlg.show()
    for _ in range(3):
        app.processEvents()
    ok = dlg.grab().save(path)
    dlg.close()
    print(f"{'OK ' if ok else 'FAIL'} {path}  ({dlg.width()}x{dlg.height()} 逻辑像素)")


def _build_and_grab(scale, path):
    os.environ["QT_SCALE_FACTOR"] = str(scale)
    import numpy as np
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])

    from xps_app import XPSFitterApp
    win = XPSFitterApp()

    # 铺一份合成数据 + 选择两个物种，让参数卡与谱图都处于"典型使用中"的样子
    x = np.arange(700.0, 740.0, 0.05)[::-1]
    y = (300.0
         + 900.0 * np.exp(-((x - 709.3) ** 2) / (2 * (1.85 / 2.355) ** 2))
         + 380.0 * np.exp(-((x - 715.5) ** 2) / (2 * (3.2 / 2.355) ** 2)))
    win.loaded_datasets = [{"name": "Fe2p_demo", "x": x, "y": y}]
    win.ui.combo_dataset.blockSignals(True)
    win.ui.combo_dataset.clear()
    win.ui.combo_dataset.addItem("1. Fe2p_demo")
    win.ui.combo_dataset.setCurrentIndex(0)
    win.ui.combo_dataset.blockSignals(False)
    win.switch_dataset()                      # 真正把 raw_x/raw_y 铺进去
    win.active_selection = {"Fe": ["Fe2+_main", "Fe2+_sat_single"]}
    win.rebuild_active_system()

    win.resize(1440, 930)
    win.show()
    for _ in range(3):
        app.processEvents()
    ok = win.grab().save(path)
    win.close()
    print(f"{'OK ' if ok else 'FAIL'} {path}  ({scale:g}x, {win.width()}x{win.height()} 逻辑像素)")


os.makedirs(OUT_DIR, exist_ok=True)
if DIALOG:
    _build_dialog_and_grab(os.path.join(OUT_DIR, f"{TAG}_{DIALOG}.png"))
else:
    _build_and_grab(1.0, os.path.join(OUT_DIR, f"{TAG}_100.png"))
    _build_and_grab(1.5, os.path.join(OUT_DIR, f"{TAG}_150.png"))
