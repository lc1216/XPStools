"""
xps_exporter.py - XPS 拟合结果多格式导出与综合物理报告生成中心
独立负责所有数据导出、参数汇总与报告格式化，未来新增导出类型只需在此扩展。
"""
import os
import datetime
import numpy as np
from PyQt6.QtWidgets import QFileDialog, QMessageBox


# ==============================================================================
# 1. 结构化物理报告生成器 (包含电荷校正、线型、峰位、FWHM、面积比等)
# ==============================================================================
def generate_detailed_report(ctx):
    """
    根据拟合上下文生成人类可读且符合 SCI 规范的完整参数与物理报告
    """
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    charge_shift = ctx.get("charge_shift", 0.0)
    line_shape = ctx.get("line_shape", "Symmetric Pseudo-Voigt")
    bg_mode = ctx.get("bg_mode", "Shirley Background")
    evaluated_components = ctx.get("evaluated_components", [])
    trapz_func = ctx.get("trapz_func", np.trapz if hasattr(np, 'trapz') else np.trapezoid)
    fit_x = ctx.get("x", np.array([]))

    lines = []
    lines.append("=" * 72)
    lines.append("                  XPS 光电子能谱高精度分峰分析综合报告")
    lines.append("=" * 72)
    lines.append(f"• 导出时间: {now_str}")
    lines.append(f"• 电荷校正平移量 (ΔBE): {charge_shift:+.2f} eV (以 C 1s = 284.80 eV 为基准)")
    lines.append(f"• 分峰线型函数 (Line Shape): {line_shape}")
    lines.append(f"• 非弹性背景模型 (Background): {bg_mode}")
    lines.append(f"• 拟合分析区间 (Binding Energy Range): {fit_x.min():.2f} eV ~ {fit_x.max():.2f} eV")
    lines.append("-" * 72)

    # 1. 各化学态分峰精细参数表
    lines.append("\n【各物种原子级分峰参数详情】")
    lines.append(f"{'元素与物种':<24} | {'中心峰位(eV)':<12} | {'FWHM(eV)':<10} | {'峰高(Counts)':<12} | {'净面积(Area)':<12}")
    lines.append("-" * 72)

    for comp in evaluated_components:
        sym = comp["sym"]
        spec = comp["spec"]
        spec_name = spec.get("name", comp["key"])
        subpeaks = comp["subpeaks"]

        for sub_y, suffix, _, _, sub_pos in subpeaks:
            sub_name = f"[{sym}] {spec_name}{suffix}"
            sub_h = float(np.max(sub_y))
            sub_area = float(abs(trapz_func(sub_y, fit_x)))
            
            # 计算近似半峰全宽 FWHM
            half_max = sub_h / 2.0
            indices = np.where(sub_y >= half_max)[0]
            if len(indices) >= 2:
                calc_fwhm = abs(fit_x[indices[-1]] - fit_x[indices[0]])
            else:
                calc_fwhm = 0.0

            lines.append(f"{sub_name:<24} | {sub_pos:<12.2f} | {calc_fwhm:<10.2f} | {sub_h:<12.1f} | {sub_area:<12.1f}")

    # 2. 定量化学态比例汇总
    lines.append("\n" + "-" * 72)
    lines.append("【价态与化学态相对含量定量分析结果 (Relative Quantification)】")
    lines.append(ctx.get("quant_report", "无定量数据"))
    lines.append("=" * 72)
    return "\n".join(lines)


# ==============================================================================
# 2. 各种导出格式的具体实现函数
# ==============================================================================

def export_matrix_data(ctx, file_path, delimiter=","):
    """导出纯数值数据矩阵 (含结合能、原始数据、基线、总拟合线及各子峰)"""
    headers = ctx.get("export_headers", [])
    columns = ctx.get("export_columns", [])
    if not columns:
        raise ValueError("无有效拟合矩阵数据！")

    data_matrix = np.column_stack(columns)
    header_str = delimiter.join(headers)
    np.savetxt(file_path, data_matrix, delimiter=delimiter, header=header_str, comments='', fmt='%.4f')


def export_text_report(ctx, file_path):
    """导出结构化文本/Markdown 报告"""
    report_content = generate_detailed_report(ctx)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(report_content)


def export_bundle_all(ctx, base_file_path):
    """同时打包导出 CSV 曲线矩阵与 TXT 物理报告"""
    root, _ = os.path.splitext(base_file_path)
    csv_path = root + "_data.csv"
    txt_path = root + "_report.txt"
    export_matrix_data(ctx, csv_path, delimiter=",")
    export_text_report(ctx, txt_path)
    return csv_path, txt_path


# ==============================================================================
# 3. 统一调度入口 (未来新增导出格式只需在 SUPPORTED_EXPORT_TYPES 中添加)
# ==============================================================================

SUPPORTED_EXPORT_TYPES = [
    ("CSV 曲线数据矩阵 (*.csv)", lambda ctx, path: export_matrix_data(ctx, path, delimiter=",")),
    ("TXT 制表符数据矩阵 (*.txt)", lambda ctx, path: export_matrix_data(ctx, path, delimiter="\t")),
    ("TXT 综合物理参数与定量报告 (*.txt)", export_text_report),
    ("Markdown 综合物理报告 (*.md)", export_text_report),
    ("打包导出 (数据CSV + 物理报告TXT) (*.csv)", export_bundle_all),
]


def export_fitting_results(parent_widget, fit_context):
    """
    通用导出调度函数：被主程序 xps_app.py 调用，弹出保存对话框并执行保存
    """
    if not fit_context:
        QMessageBox.warning(parent_widget, "未拟合", "请先执行分峰拟合后再导出数据！")
        return

    filter_str = ";;".join([t[0] for t in SUPPORTED_EXPORT_TYPES]) + ";;All Files (*)"
    
    file_path, selected_filter = QFileDialog.getSaveFileName(
        parent_widget, "导出 XPS 拟合结果 / 报告", "", filter_str
    )
    if not file_path:
        return

    try:
        # 查找匹配的导出处理函数
        handler = None
        for type_name, func in SUPPORTED_EXPORT_TYPES:
            if selected_filter.startswith(type_name.split(" ")[0]):
                handler = func
                break
        
        # 兜底：根据文件后缀判断
        if handler is None:
            if file_path.lower().endswith(".txt"):
                handler = export_text_report
            else:
                handler = lambda ctx, path: export_matrix_data(ctx, path, delimiter=",")

        handler(fit_context, file_path)
        QMessageBox.information(
            parent_widget, 
            "导出成功", 
            f"拟合结果已成功导出！\n\n保存路径:\n{file_path}"
        )
    except Exception as e:
        QMessageBox.critical(parent_widget, "导出失败", f"写入文件时发生错误:\n{str(e)}")