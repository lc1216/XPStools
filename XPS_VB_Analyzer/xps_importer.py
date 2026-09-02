"""
xps_importer.py - XPS 光电子能谱多源数据导入与解析调度引擎 (独立解耦模块)
支持格式：
1. 仪器导出带元数据文本 (.txt / .dat / .csv / 剪贴板)，如 Kratos/Thermo/PHI
2. 复杂多表头/跨行表头 Excel 工作簿 (.xlsx / .xls，支持 Thermo Avantage 导出格式及 1 对 N 通道广播)
3. 纯数值矩阵文本文件
"""
import os
import io
import numpy as np
import pandas as pd


# ==============================================================================
# 0. 通用数据清洗与校验工具函数
# ==============================================================================
def validate_and_clean_dataset(name, x_raw, y_raw, min_points=5):
    """
    统一数据契约校验：
    1. 强制转换为 1D numpy.float64 数组；
    2. 剔除包含 NaN/Inf 的无效点；
    3. 校验点数是否达到最小分析阈值。
    """
    try:
        x = np.asarray(x_raw, dtype=np.float64).flatten()
        y = np.asarray(y_raw, dtype=np.float64).flatten()
        
        m_len = min(len(x), len(y))
        x, y = x[:m_len], y[:m_len]
        
        valid_mask = np.isfinite(x) & np.isfinite(y)
        x_clean = x[valid_mask]
        y_clean = y[valid_mask]
        
        if len(x_clean) >= min_points:
            return {
                "name": str(name).strip(),
                "x": x_clean,
                "y": y_clean
            }
    except Exception:
        pass
    return None


# ==============================================================================
# 1. 仪器文本数据智能解析器 (处理带 Dataset/Dwell Time/表头的文本与剪贴板)
# ==============================================================================
def parse_instrument_text_stream(text_stream, default_source_name="文本数据"):
    """
    流式解析带有元数据表头的 XPS 文本：
    - 支持识别 'Binding Energy' 与 'Intensity' 列
    - 支持自动提取第一行 'Dataset ...' 作为通道名称
    - 兼容一个文件内包含多个 Dataset 数据块的情况
    - 兜底兼容纯数值矩阵
    """
    lines = [line.rstrip() for line in text_stream.splitlines() if line.strip()]
    if not lines:
        return []

    datasets = []
    current_dataset_name = default_source_name
    header_col_indices = None
    data_rows = []

    def commit_block(name, header_indices, rows):
        if not rows:
            return None
        try:
            arr = np.array(rows, dtype=np.float64)
            if header_indices:
                be_idx, int_idx = header_indices
                x_vals = arr[:, be_idx]
                y_vals = arr[:, int_idx]
            else:
                x_vals = arr[:, 0]
                y_vals = arr[:, 1]
            return validate_and_clean_dataset(name, x_vals, y_vals)
        except Exception:
            return None

    for line in lines:
        line_strip = line.strip()
        line_lower = line_strip.lower()

        # 1. 捕获 Dataset 标签行 (如 "Dataset Bi 4f:5(BC-18-04-2018)")
        if line_lower.startswith("dataset"):
            if data_rows:
                ds = commit_block(current_dataset_name, header_col_indices, data_rows)
                if ds:
                    datasets.append(ds)
                data_rows = []
                header_col_indices = None
            
            parts = line_strip.split(":", 1)
            if len(parts) > 1:
                current_dataset_name = parts[0].replace("Dataset", "").strip() + " " + parts[1].strip()
            else:
                current_dataset_name = line_strip
            continue

        # 2. 捕获列名行 (包含 binding energy / be)
        if any(k in line_lower for k in ["binding energy", "b.e.", "结合能", "binding"]):
            delimiter = '\t' if '\t' in line_strip else None
            headers = [h.strip().lower() for h in line_strip.split(delimiter) if h.strip()]
            
            be_c = None
            int_c = None
            for idx, h in enumerate(headers):
                if any(k in h for k in ["binding", "b.e.", "结合能"]):
                    be_c = idx
                elif any(k in h for k in ["intensity", "cps", "counts", "count", "强度"]):
                    int_c = idx

            if be_c is not None:
                if int_c is None:
                    int_c = be_c + 1
                header_col_indices = (be_c, int_c)
            continue

        # 3. 忽略其他元数据行
        if any(meta in line_lower for meta in ["dwell time", "sweeps", "scan", "kinetic energy", "transmission"]):
            tokens = line_strip.split()
            try:
                [float(tok) for tok in tokens]
            except ValueError:
                continue

        # 4. 数值数据行累加
        tokens = line_strip.split()
        try:
            vals = [float(tok) for tok in tokens]
            if len(vals) >= 2:
                data_rows.append(vals)
        except ValueError:
            continue

    if data_rows:
        ds = commit_block(current_dataset_name, header_col_indices, data_rows)
        if ds:
            datasets.append(ds)

    if not datasets:
        try:
            mat = np.loadtxt(io.StringIO("\n".join(lines)), dtype=np.float64)
            return parse_delimited_matrix(mat, source_name=default_source_name)
        except Exception:
            pass

    return datasets


# ==============================================================================
# 2. 纯数值矩阵解析器
# ==============================================================================
def parse_delimited_matrix(matrix, source_name="文本数据"):
    datasets = []
    matrix = np.asarray(matrix, dtype=np.float64)
    if matrix.ndim == 1:
        matrix = matrix.reshape(-1, 1)

    n_cols = matrix.shape[1]
    n_pairs = n_cols // 2

    for i in range(n_pairs):
        col_x_idx = i * 2
        col_y_idx = i * 2 + 1
        letter = chr(65 + i) if i < 26 else f"{i+1}"
        ds = validate_and_clean_dataset(
            f"{source_name} 通道 {letter} (列{col_x_idx+1}, 列{col_y_idx+1})",
            matrix[:, col_x_idx],
            matrix[:, col_y_idx]
        )
        if ds:
            datasets.append(ds)

    return datasets


# ==============================================================================
# 3. 增强型 Excel 文件解析器 (.xlsx / .xls)
# 针对跨行表头 (Binding Energy / eV, Raw Spectrum / Counts) 及单 X 轴多 Y 轴深度优化
# ==============================================================================
def parse_excel_file(file_path):
    datasets = []
    excel_obj = pd.ExcelFile(file_path)

    for sheet_name in excel_obj.sheet_names:
        try:
            df_raw = pd.read_excel(excel_obj, sheet_name=sheet_name, header=None)
            if df_raw.empty:
                continue

            sheet_prefix = f"[{sheet_name}] " if len(excel_obj.sheet_names) > 1 else ""

            # ------------------------------------------------------------------
            # 阶段 1: 扫描表头定位主行与数据起始行
            # ------------------------------------------------------------------
            header_row_idx = None
            max_scan = min(45, len(df_raw))

            for r_idx in range(max_scan):
                row_vals = [str(v).strip() for v in df_raw.iloc[r_idx].values if pd.notna(v)]
                row_str_lower = " ".join(row_vals).lower()
                
                # 排除像 "Binding Energy -> 198.5" 这种单项注释行 (通常有效单元格极少且带箭头符号)
                if ("->" in row_str_lower or "-->" in row_str_lower) and len(row_vals) <= 2:
                    continue

                # 只要包含结合能的核心关键词
                if any(k in row_str_lower for k in ["binding energ", "binding", "b.e.", "结合能", "be(ev)", "be (ev)"]):
                    header_row_idx = r_idx
                    break

            if header_row_idx is not None:
                # 检查下一行是否是单位说明行 (如 eV, Counts, CPS, a.u.)
                data_start_idx = header_row_idx + 1
                unit_row_idx = None
                if data_start_idx < len(df_raw):
                    next_row_str = " ".join([str(v).strip().lower() for v in df_raw.iloc[data_start_idx].values if pd.notna(v)])
                    if any(u in next_row_str for u in ["ev", "counts", "cps", "c/s", "intensity", "a.u."]):
                        unit_row_idx = data_start_idx
                        data_start_idx += 1

                # 进一步寻找首个纯数值行，确保跳过所有多余的文本头
                while data_start_idx < len(df_raw):
                    test_row = df_raw.iloc[data_start_idx].dropna()
                    if not test_row.empty:
                        try:
                            # 如果至少有一个数值能被转为 float，认为数据行开始
                            pd.to_numeric(test_row, errors='raise')
                            break
                        except ValueError:
                            data_start_idx += 1
                    else:
                        data_start_idx += 1

                # --------------------------------------------------------------
                # 阶段 2: 提取并重构多行符合表头名
                # --------------------------------------------------------------
                n_cols = df_raw.shape[1]
                col_headers = []

                for c in range(n_cols):
                    h_val = str(df_raw.iloc[header_row_idx, c]).strip() if pd.notna(df_raw.iloc[header_row_idx, c]) else ""
                    if h_val.lower() == "nan": h_val = ""

                    u_val = ""
                    if unit_row_idx is not None:
                        u_candidate = str(df_raw.iloc[unit_row_idx, c]).strip() if pd.notna(df_raw.iloc[unit_row_idx, c]) else ""
                        if u_candidate.lower() != "nan":
                            u_val = u_candidate

                    # 组合表头
                    if h_val and u_val and (u_val.lower() not in h_val.lower()):
                        combined_name = f"{h_val} ({u_val})"
                    elif h_val:
                        combined_name = h_val
                    elif u_val:
                        combined_name = u_val
                    else:
                        combined_name = f"列{c+1}"

                    col_headers.append(combined_name)

                # --------------------------------------------------------------
                # 阶段 3: 提取数值切片并建立 X-Y 映射
                # --------------------------------------------------------------
                data_df = df_raw.iloc[data_start_idx:].copy()
                data_df = data_df.apply(pd.to_numeric, errors='coerce')

                # 定位结合能 (BE) 列
                be_col_idx = None
                for c in range(n_cols):
                    col_lower = col_headers[c].lower()
                    if any(k in col_lower for k in ["binding", "b.e.", "结合能", "be"]):
                        be_col_idx = c
                        break

                # 如果成功定位到了结合能 X 轴
                if be_col_idx is not None:
                    x_series = data_df.iloc[:, be_col_idx]
                    
                    # 遍历该 X 轴右侧/同表的所有可能强度列
                    for c in range(n_cols):
                        if c == be_col_idx:
                            continue

                        y_series = data_df.iloc[:, c]
                        # 仅处理有效数值点足够多的列
                        valid_cnt = (pd.notna(x_series) & pd.notna(y_series)).sum()
                        if valid_cnt >= 5:
                            col_label = col_headers[c]
                            # 优先给原始谱 (Raw Spectrum) 醒目标注
                            is_raw = any(k in col_label.lower() for k in ["raw", "spectrum", "原始", "counts", "cps"])
                            tag = " [推荐拟合]" if is_raw and "m-cl" not in col_label.lower() else ""
                            
                            ds = validate_and_clean_dataset(
                                f"{sheet_prefix}{col_label}{tag}",
                                x_series,
                                y_series
                            )
                            if ds:
                                # 如果是原始谱，插入到最前面作为默认选中项
                                if is_raw and "m-cl" not in col_label.lower():
                                    datasets.insert(0, ds)
                                else:
                                    datasets.append(ds)
                else:
                    # 未找到明确的 BE 标识时，按两两成对回退解析
                    num_df = data_df.dropna(how='all', axis=1)
                    n_pairs = num_df.shape[1] // 2
                    for p in range(n_pairs):
                        ds = validate_and_clean_dataset(
                            f"{sheet_prefix}数据对 #{p+1}",
                            num_df.iloc[:, p * 2],
                            num_df.iloc[:, p * 2 + 1]
                        )
                        if ds:
                            datasets.append(ds)

            else:
                # 无法识别表头时的纯数字矩阵回退
                data_df = df_raw.apply(pd.to_numeric, errors='coerce').dropna(how='all').dropna(how='all', axis=1)
                n_pairs = data_df.shape[1] // 2
                for p in range(n_pairs):
                    ds = validate_and_clean_dataset(
                        f"{sheet_prefix}数据对 #{p+1}",
                        data_df.iloc[:, p * 2],
                        data_df.iloc[:, p * 2 + 1]
                    )
                    if ds:
                        datasets.append(ds)

        except Exception:
            continue

    return datasets


# ==============================================================================
# 4. 外部调用接口
# ==============================================================================
SUPPORTED_FILE_FILTER = (
    "所有支持格式 (*.xlsx *.xls *.txt *.dat *.csv);;"
    "Excel 工作簿 (*.xlsx *.xls);;"
    "文本/仪器导出数据 (*.txt *.dat *.csv);;"
    "All Files (*)"
)


def get_supported_file_filters():
    return SUPPORTED_FILE_FILTER


def import_datasets_from_file(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()

    if ext in ['.xlsx', '.xls']:
        return parse_excel_file(file_path)
    else:
        content = None
        for enc in ['utf-8', 'gbk', 'latin1', 'utf-16']:
            try:
                with open(file_path, 'r', encoding=enc) as f:
                    content = f.read()
                break
            except Exception:
                continue
        if content is None:
            raise ValueError(f"无法以常见编码解析文件: {file_path}")

        file_name = os.path.basename(file_path)
        return parse_instrument_text_stream(content, default_source_name=file_name)


def import_datasets_from_clipboard(text_content):
    return parse_instrument_text_stream(text_content, default_source_name="剪贴板数据")