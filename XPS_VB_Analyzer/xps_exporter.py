"""
xps_exporter.py - XPS 拟合结果多格式导出与高精度物理参数报告生成中心
独立负责所有数据矩阵导出、物理参数汇总与 SCI 格式化报告生成。
"""
import os
import datetime
import numpy as np
from PyQt6.QtWidgets import QFileDialog, QMessageBox

from xps_database import get_trapz_func


# ==============================================================================
# 1. 结构化物理参数与实验状态报告生成器
# ==============================================================================
def generate_detailed_report(ctx):
    """
    根据拟合上下文上下文生成符合 SCI 论文发表规范的综合物理参数报告
    """
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    charge_shift = ctx.get("charge_shift", 0.0)
    line_shape = ctx.get("line_shape", "Symmetric Pseudo-Voigt")
    bg_mode = ctx.get("bg_mode", "Shirley Background")
    evaluated_components = ctx.get("evaluated_components", [])
    trapz_func = ctx.get("trapz_func") or get_trapz_func()
    fit_x = ctx.get("x", np.array([]))

    lines = []
    lines.append("=" * 86)
    lines.append("                    XPS 光电子能谱高精度分峰拟合物理参数报告")
    lines.append("=" * 86)
    lines.append(f"• 报告生成时间: {now_str}")
    lines.append(f"• 电荷校正平移量 (ΔBE): {charge_shift:+.2f} eV (已按 C 1s = 284.80 eV 或用户指定标准对齐)")
    lines.append(f"• 分峰线型数学模型 (Line Shape): {line_shape}")
    lines.append(f"• 非弹性散射背景模型 (Background): {bg_mode}")
    if len(fit_x) > 0:
        lines.append(f"• 结合能分析区间 (Binding Energy Window): {fit_x.min():.2f} eV ~ {fit_x.max():.2f} eV (共 {len(fit_x)} 个数据点)")
    lines.append("-" * 86)

    # 1. 各物种原子级分峰精细参数表
    lines.append("\n【各物种原子级分峰参数详情 (Deconvolution Peak Parameters)】")
    header_fmt = "{:<26} | {:<12} | {:<10} | {:<12} | {:<12} | {:<10}"
    row_fmt = "{:<26} | {:<12.2f} | {:<10.2f} | {:<12.1f} | {:<12.1f} | {:<10.2f}%"
    
    lines.append(header_fmt.format("元素与分峰轨道", "中心峰位(eV)", "FWHM(eV)", "峰高(Counts)", "净面积(Area)", "峰面积占比"))
    lines.append("-" * 86)

    # 先统计总峰面积用于计算各子峰占比
    total_net_area = 0.0
    for comp in evaluated_components:
        for sub_y, _, _, _, _ in comp["subpeaks"]:
            total_net_area += float(abs(trapz_func(sub_y, fit_x)))

    for comp in evaluated_components:
        sym = comp["sym"]
        spec = comp["spec"]
        spec_name = spec.get("name", comp["key"])
        subpeaks = comp["subpeaks"]

        for sub_y, suffix, _, _, sub_pos in subpeaks:
            sub_name = f"[{sym}] {spec_name}{suffix}"
            sub_h = float(np.max(sub_y))
            sub_area = float(abs(trapz_func(sub_y, fit_x)))
            area_pct = (sub_area / max(total_net_area, 1e-12)) * 100.0
            
            # 计算半峰全宽 (FWHM)
            half_max = sub_h / 2.0
            indices = np.where(sub_y >= half_max)[0]
            if len(indices) >= 2:
                calc_fwhm = abs(fit_x[indices[-1]] - fit_x[indices[0]])
            else:
                calc_fwhm = 0.0

            lines.append(row_fmt.format(sub_name, sub_pos, calc_fwhm, sub_h, sub_area, area_pct))

    # 2. 定量化学态比例汇总
    lines.append("\n" + "-" * 86)
    lines.append("【价态与化学态相对含量定量分析结果 (Relative Quantification)】")
    quant_str = ctx.get("quant_report", "无定量数据")
    lines.append(quant_str)
    lines.append("=" * 86)
    return "\n".join(lines)


# ==============================================================================
# 2. 各种导出格式的具体实现函数
# ==============================================================================

def export_matrix_data(ctx, file_path, delimiter=","):
    """导出纯数值曲线数据矩阵 (含结合能、原始数据、基线、总拟合线及各子峰)"""
    headers = ctx.get("export_headers", [])
    columns = ctx.get("export_columns", [])
    if not columns:
        raise ValueError("无有效拟合矩阵数据！")

    data_matrix = np.column_stack(columns)
    header_str = delimiter.join(headers)
    np.savetxt(file_path, data_matrix, delimiter=delimiter, header=header_str, comments='', fmt='%.4f')


def export_text_report(ctx, file_path):
    """导出结构化文本/Markdown 格式的物理参数综合报告"""
    report_content = generate_detailed_report(ctx)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(report_content)


def export_bundle_all(ctx, base_file_path):
    """打包导出：同时导出 CSV 曲线矩阵与 TXT 物理参数报告"""
    root, _ = os.path.splitext(base_file_path)
    csv_path = root + "_data.csv"
    txt_path = root + "_physical_report.txt"
    export_matrix_data(ctx, csv_path, delimiter=",")
    export_text_report(ctx, txt_path)
    return csv_path, txt_path


# ==============================================================================
# 3. 统一调度入口与格式注册表 (未来扩展格式在此添加即可)
# ==============================================================================

SUPPORTED_EXPORT_TYPES = [
    ("TXT 综合物理参数与定量报告 (*.txt)", export_text_report),
    ("Markdown 综合物理报告 (*.md)", export_text_report),
    ("打包导出 (数据CSV + 物理报告TXT) (*.csv)", export_bundle_all),
    ("CSV 曲线数据矩阵 (*.csv)", lambda ctx, path: export_matrix_data(ctx, path, delimiter=",")),
    ("TXT 制表符数据矩阵 (*.txt)", lambda ctx, path: export_matrix_data(ctx, path, delimiter="\t")),
]


def resolve_export_handler(selected_filter, file_path):
    """
    按用户选中的过滤器解析导出函数。

    必须用**完整过滤器字符串**精确匹配：此前用 startswith(第一段单词) 匹配，而
    "TXT 综合物理参数与定量报告" 与 "TXT 制表符数据矩阵" 的第一段都是 "TXT"，
    导致后者永远命中前者，"制表符矩阵" 这个导出格式实际不可达。
    过滤器为空/不识别时按扩展名兜底。
    """
    names = [item[0] for item in SUPPORTED_EXPORT_TYPES]
    if selected_filter in names:
        return SUPPORTED_EXPORT_TYPES[names.index(selected_filter)][1]

    ext = os.path.splitext(file_path)[1].lower()
    if ext in (".txt", ".md"):
        return export_text_report
    return lambda ctx, path: export_matrix_data(ctx, path, delimiter=",")


def export_fitting_results(parent_widget, fit_context):
    """
    通用导出调度函数：被主程序 xps_app.py 调用，弹出保存对话框并执行写入
    """
    if not fit_context:
        QMessageBox.warning(parent_widget, "未拟合", "请先执行分峰拟合后再导出数据！")
        return

    filter_str = ";;".join([t[0] for t in SUPPORTED_EXPORT_TYPES]) + ";;All Files (*)"
    
    file_path, selected_filter = QFileDialog.getSaveFileName(
        parent_widget, "导出 XPS 拟合结果 / 物理参数报告", "", filter_str
    )
    if not file_path:
        return

    try:
        handler = resolve_export_handler(selected_filter or "", file_path)
        handler(fit_context, file_path)
        QMessageBox.information(
            parent_widget, 
            "导出成功", 
            f"XPS 物理参数报告 / 拟合数据已成功导出！\n\n保存路径:\n{file_path}"
        )
    except Exception as e:
        QMessageBox.critical(parent_widget, "导出失败", f"写入文件时发生错误:\n{str(e)}")