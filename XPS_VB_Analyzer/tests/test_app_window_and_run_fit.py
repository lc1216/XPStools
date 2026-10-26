# -*- coding: utf-8 -*-
"""主程序窗口接线与 run_fit 反馈测试（P0-3 的 GUI 侧）。

契约:
1. 选择物种后，主程序必须把 Min/Max BE 设成该物种所属能区的窗口；
2. 窗口内数据点不足时，run_fit 必须弹出明确提示，而不是静默 return；
3. 未加载数据时点拟合，也必须给出提示；
4. 窗口内没有数据时，顶部状态条必须显示出可见的警告（不能只是清空画布）。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402


class SkipTest(Exception):
    pass


_QAPP = None


def _qapp():
    global _QAPP
    try:
        from PyQt6.QtWidgets import QApplication
    except Exception as exc:                          # noqa: BLE001
        raise SkipTest(f"PyQt6 不可用: {exc}")
    _QAPP = QApplication.instance() or QApplication([])
    return _QAPP


def _make_app(raw_x=None):
    _qapp()
    try:
        from xps_app import XPSFitterApp
    except Exception as exc:                          # noqa: BLE001
        raise SkipTest(f"无法导入 xps_app: {exc}")
    win = XPSFitterApp()
    if raw_x is not None:
        win.raw_x_original = np.asarray(raw_x, dtype=float)
        win.raw_y = np.full_like(win.raw_x_original, 500.0)
        win.raw_x = win.raw_x_original.copy()
    return win


def _capture_warnings(monkeypatch_target="xps_app"):
    """把 QMessageBox.warning 换成记录器，避免弹窗阻塞测试。"""
    import importlib
    mod = importlib.import_module(monkeypatch_target)
    calls = []
    original = mod.QMessageBox.warning

    def fake_warning(parent, title, text, *args, **kwargs):
        calls.append((title, text))
        return mod.QMessageBox.StandardButton.Ok

    mod.QMessageBox.warning = staticmethod(fake_warning)
    return calls, lambda: setattr(mod.QMessageBox, "warning", original)


# --------------------------------------------------------------------------
# 1. 窗口接线
# --------------------------------------------------------------------------
def test_app_applies_ce_3d_window_instead_of_4d_default():
    win = _make_app()
    try:
        win.active_selection = {"Ce": ["Ce4+_3d_v_u"]}
        win.rebuild_active_system()
        lo = win.ui.spin_range_min.value()
        hi = win.ui.spin_range_max.value()
        assert lo > 800.0, f"Ce 3d 窗口下限被设成 {lo}，仍落在 4d 能区"
        assert hi > 895.0, f"Ce 3d 窗口上限 {hi} 装不下 3d3/2 伴峰 (~901 eV)"
        assert not (lo <= 102.0 <= hi)
        win.ui.spin_range_min.setValue(881.0)
        win.ui.spin_range_max.setValue(902.0)
    finally:
        win.close()


def test_app_keeps_mo_window_as_before():
    """单能区元素沿用专家区间；但窗口可能按物种背景余量向外扩（不得窄于 DEFAULT_RANGE）。"""
    win = _make_app()
    try:
        win.active_selection = {"Mo": ["Mo4+"]}
        win.rebuild_active_system()
        lo, hi = win.ui.spin_range_min.value(), win.ui.spin_range_max.value()
        assert lo <= 225.0 + 1e-6 and hi >= 240.0 - 1e-6, (
            f"Mo 窗口 ({lo}, {hi}) 比 DEFAULT_RANGE (225, 240) 更窄")
        assert hi - lo < 40.0, f"Mo 窗口 ({lo}, {hi}) 过宽，像是并进了别的能区"
    finally:
        win.close()


def test_app_window_covers_every_selected_species_peak():
    win = _make_app()
    try:
        for sym, keys, must_cover in [("P", ["P_2s"], 190.0),
                                      ("Sb", ["Sb_4d"], 33.8),
                                      ("Si", ["Si_2s"], 153.2),
                                      ("Gd", ["Gd3+_4d_main"], 142.5)]:
            win.active_selection = {sym: keys}
            win.rebuild_active_system()
            lo = win.ui.spin_range_min.value()
            hi = win.ui.spin_range_max.value()
            assert lo <= must_cover <= hi, f"{sym} 窗口 [{lo}, {hi}] 未覆盖 {must_cover} eV"
    finally:
        win.close()


# --------------------------------------------------------------------------
# 2. run_fit 必须有反馈
# --------------------------------------------------------------------------
def test_run_fit_warns_when_window_holds_no_data():
    win = _make_app(np.linspace(280.0, 295.0, 600))     # C 1s 数据
    try:
        win.active_selection = {"Ce": ["Ce4+_3d_v_u"]}   # Ce 3d 窗口 ≈ 873~924
        win.rebuild_active_system()
        assert win.fit_x is None or len(win.fit_x) < 10, "测试前提: 窗口内应无数据"
        calls, restore = _capture_warnings()
        try:
            win.run_fit()
        finally:
            restore()
        assert calls, "run_fit 静默返回，没有给出任何提示"
        title, text = calls[0]
        assert "数据点" in text, f"提示未说明点数: {text!r}"
        assert "280" in text or "295" in text, f"提示未给出数据实际覆盖范围: {text!r}"
    finally:
        win.close()


def test_run_fit_warns_when_no_dataset_loaded():
    win = _make_app()
    try:
        win.active_selection = {"Mo": ["Mo4+"]}
        win.rebuild_active_system()
        calls, restore = _capture_warnings()
        try:
            win.run_fit()
        finally:
            restore()
        assert calls, "未加载数据时 run_fit 静默返回"
        assert "数据" in calls[0][1]
    finally:
        win.close()


def test_run_fit_still_warns_for_missing_selection():
    win = _make_app(np.linspace(224.0, 236.0, 400))
    try:
        win.active_selection = {}
        win.rebuild_active_system()
        calls, restore = _capture_warnings()
        try:
            win.run_fit()
        finally:
            restore()
        assert calls, "未选元素时 run_fit 静默返回"
        assert "元素" in calls[0][1] or "组分" in calls[0][1]
    finally:
        win.close()


# --------------------------------------------------------------------------
# 3. 无数据时状态条必须有可见警告
# --------------------------------------------------------------------------
def test_banner_warns_when_selected_window_has_no_data():
    win = _make_app(np.linspace(280.0, 295.0, 600))
    try:
        win.active_selection = {"Ce": ["Ce4+_3d_v_u"]}
        win.rebuild_active_system()
        banner = win.ui.banner_info.text()
        assert "⚠" in banner, f"状态条没有警告: {banner!r}"
        assert "数据点" in banner, f"警告未说明点数: {banner!r}"
        assert "Ce4+" in banner, f"警告覆盖了组分信息: {banner!r}"

        # 换回能装下的窗口后警告应消失
        win.ui.spin_range_min.setValue(280.0)
        win.ui.spin_range_max.setValue(295.0)
        banner = win.ui.banner_info.text()
        assert "⚠" not in banner, f"警告未被清除: {banner!r}"
        assert "Ce4+" in banner
    finally:
        win.close()


def test_banner_warns_when_selection_spans_two_energy_regions():
    """同时选中 Ce 4d 与 Ce 3d 这类跨能区组合时，必须提示单一窗口拟合不适用。"""
    win = _make_app(np.linspace(100.0, 930.0, 8301))
    try:
        win.active_selection = {"Ce": ["Ce4+_4d", "Ce4+_3d_v_u"]}
        win.rebuild_active_system()
        banner = win.ui.banner_info.text()
        assert "⚠" in banner, f"跨能区选择没有警告: {banner!r}"
        assert "能区" in banner, f"警告未说明能区问题: {banner!r}"
    finally:
        win.close()


def test_switch_dataset_after_selecting_species_keeps_window_and_data():
    """交互守卫: "先选物种、再载数据" 时 switch_dataset 不得把物种窗口顶掉。

    switch_dataset 在数据与当前窗口不相交时会 reset_to_full_range()，
    该判断必须与本模块新引入的物种窗口相容。
    """
    win = _make_app()
    try:
        win.active_selection = {"Ce": ["Ce4+_3d_v_u"]}
        win.rebuild_active_system()
        lo = win.ui.spin_range_min.value()
        hi = win.ui.spin_range_max.value()

        x = np.linspace(870.0, 930.0, 1201)
        win.loaded_datasets = [{"name": "Ce3d", "x": x, "y": np.full_like(x, 500.0)}]
        win.ui.combo_dataset.blockSignals(True)
        win.ui.combo_dataset.clear()
        win.ui.combo_dataset.addItem("1. Ce3d")
        win.ui.combo_dataset.blockSignals(False)
        win.switch_dataset()

        assert (win.ui.spin_range_min.value(), win.ui.spin_range_max.value()) == (lo, hi), (
            "载入数据后物种窗口被覆盖")
        assert len(win.fit_x) > 10, "窗口内没有取到数据点"
        assert win.fit_x.min() >= 870.0 and win.fit_x.max() <= 930.0
    finally:
        win.close()


class _FakeEvent:
    """最小化的 matplotlib 事件替身，用于直接驱动拖拽命中判定。"""

    def __init__(self, x, y, button=1, inaxes=None):
        self.xdata, self.ydata, self.button, self.inaxes = x, y, button, inaxes


def test_drag_hit_test_uses_both_axes_not_only_x():
    """位置圆点与半峰宽方块可能处在相近的 x 上，命中判定必须同时看 y。

    否则点击"半峰宽方块"会被同 x 的"位置圆点"抢走（列表里 pos 在前）。
    """
    win = _make_app(np.linspace(770.0, 812.0, 500))
    try:
        win.active_selection = {"Co": ["Co3+_main"]}
        win.rebuild_active_system()
        win.ui.btn_toggle_drag.setChecked(True)
        win.ui.render_drag_handles(win.fit_x, win.fit_y)

        handles = win.ui.drag_handles
        pos_h = next(h for h in handles if h["type"] == "pos")
        fwhm_h = next(h for h in handles if h["type"] == "fwhm")

        # 在"两块都够得着"的 x 上、但 y 对准半峰宽方块
        x_mid = 0.5 * (pos_h["x"] + fwhm_h["x"])
        win.ui.active_drag_target = None
        win.ui.on_mouse_press(_FakeEvent(x_mid, fwhm_h["y"], inaxes=win.ui.ax_main))
        assert win.ui.active_drag_target is fwhm_h, (
            "点击半峰宽方块被同 x 的位置圆点抢走了（命中判定只看 x）")

        win.ui.active_drag_target = None
        win.ui.on_mouse_press(_FakeEvent(pos_h["x"], pos_h["y"], inaxes=win.ui.ax_main))
        assert win.ui.active_drag_target is pos_h, "位置圆点本身必须仍可命中"

        win.ui.active_drag_target = None
        win.ui.on_mouse_press(_FakeEvent(pos_h["x"], fwhm_h["y"] * 3.0, inaxes=win.ui.ax_main))
        assert win.ui.active_drag_target is None, "远离所有手柄的空点击不应命中"
    finally:
        win.close()


def test_app_runs_database_selfcheck_at_startup():
    """启动时必须自检元素库契约，并在干净数据下保持拟合可用。"""
    win = _make_app()
    try:
        assert hasattr(win, "data_errors"), "主程序没有执行元素库自检"
        assert win.data_errors == [], f"真实数据库自检报错: {win.data_errors}"
        win.active_selection = {"Fe": ["Fe2+_main"]}
        win.rebuild_active_system()
        assert win.ui.btn_fit.isEnabled(), "数据干净时拟合按钮应可用"
    finally:
        win.close()


# --------------------------------------------------------------------------
# 无 pytest 时的直跑入口
# --------------------------------------------------------------------------
if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items())
             if n.startswith("test_") and callable(f)]
    failed, skipped = [], []
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except SkipTest as exc:
            skipped.append(name)
            print(f"SKIP  {name}: {exc}")
        except Exception as exc:                      # noqa: BLE001
            failed.append(name)
            print(f"FAIL  {name}: {type(exc).__name__}: {(str(exc).splitlines() or [chr(34)+chr(34)])[0]}")
    print(f"\n{len(tests) - len(failed) - len(skipped)}/{len(tests)} passed, {len(skipped)} skipped")
    if failed:
        print("failed:", ", ".join(failed))
    sys.exit(1 if failed else 0)
