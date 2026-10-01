"""
xps_importer.py - XPS 光电子能谱多源数据导入与多通道解析引擎 (稳定发行版)
支持格式：
1. 单文件多通道并列数据 (如 2N 列: X1, Y1, X2, Y2... 或 1+N 列: X, Y1, Y2...)
2. 仪器导出带元数据文本 (.txt / .dat / .csv / 剪贴板)，如 Kratos / Thermo / PHI
3. 复杂多表头/跨行表头 Excel 工作簿 (.xlsx / .xls，支持 Thermo Avantage 导出格式及 1 对 N 广播)
"""
import os
import io
import numpy as np
import pandas as pd


# ==============================================================================
# 0. 通用数据清洗与契约校验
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
# 0b. 能区断点检测: 防止多段能谱被"焊"成一个数据集
# ==============================================================================
_MIN_JUMP_EV = 5.0          # 相邻点结合能之差的最小绝对跳变阈值 (eV)
_JUMP_STEP_FACTOR = 25.0    # 或者超过步长中位数的该倍数即视为断点


def split_discontinuous_series(x, y, min_jump_ev=_MIN_JUMP_EV, step_factor=_JUMP_STEP_FACTOR):
    """
    按能区跳变把一个序列拆成若干连续片段 (片段列表 [(x, y), ...])。

    判据 (保守): 相邻点结合能之差 |Δx| 超过 max(min_jump_ev, step_factor × 步长中位数) 处断开。
    正常扫描 (含乱序、重复点、粗细步长) 不会被误拆；而两个被拼在一起的能区
    (如 C 1s 与 O 1s) 之间必然存在远大于步长的跳变，会被拆开。
    """
    x_arr = np.asarray(x, dtype=np.float64)
    y_arr = np.asarray(y, dtype=np.float64)
    if x_arr.size < 3:
        return [(x_arr, y_arr)]

    dx = np.abs(np.diff(x_arr))
    steps = dx[np.isfinite(dx) & (dx > 0.0)]
    if steps.size == 0:
        return [(x_arr, y_arr)]

    limit = max(float(min_jump_ev), float(step_factor) * float(np.median(steps)))
    breaks = np.where(np.isfinite(dx) & (dx > limit))[0]
    if breaks.size == 0:
        return [(x_arr, y_arr)]

    cuts = np.unique(breaks + 1)        # dx[i] 是 x[i]→x[i+1] 的跳变 → 在第 i+1 个点前切
    segments = [(seg_x, seg_y)
                for seg_x, seg_y in zip(np.split(x_arr, cuts), np.split(y_arr, cuts))
                if seg_x.size > 0]
    return segments or [(x_arr, y_arr)]


def segment_datasets(name, x_raw, y_raw, min_points=5):
    """
    校验清洗数据，并在发现多个能区时拆成多个数据集返回。

    断点拆分在 validate 之后进行，因此每个片段独立受 min_points 约束。
    """
    ds = validate_and_clean_dataset(name, x_raw, y_raw, min_points=min_points)
    if ds is None:
        return []

    segments = split_discontinuous_series(ds["x"], ds["y"])
    if len(segments) <= 1:
        return [ds]

    results = []
    for idx, (seg_x, seg_y) in enumerate(segments, start=1):
        seg_ds = validate_and_clean_dataset(f"{name} (段{idx})", seg_x, seg_y, min_points=min_points)
        if seg_ds:
            results.append(seg_ds)
    return results


def dedupe_dataset_names(datasets):
    """同名数据集追加序号，避免下拉框里无法区分 (多段能谱/多通道常见)。"""
    seen = {}
    for ds in datasets:
        base = ds["name"]
        seen[base] = seen.get(base, 0) + 1
        if seen[base] > 1:
            ds["name"] = f"{base} (第{seen[base]}块)"
    return datasets


# ==============================================================================
# 1. 自适应多通道矩阵分解器 (核心支持单文件多通道)
# ==============================================================================
def split_matrix_to_datasets(matrix, base_name="数据", col_names=None):
    """
    智能解耦多通道矩阵：
    - 2 列: 识别为标准单通道 (X, Y)
    - 2N 列 (4, 6, 8...): 自动判定为成对多通道 (X1, Y1, X2, Y2...) 或共享结合能 (X, Y1, Y2...)
    - 奇数列 (3, 5...): 自动以第 1 列为公共结合能 X 轴广播至后续所有 Y 轴
    """
    results = []
    matrix = np.asarray(matrix, dtype=np.float64)
    if matrix.ndim == 1:
        matrix = matrix.reshape(-1, 1)

    n_rows, n_cols = matrix.shape
    if n_cols < 2 or n_rows < 5:
        return results

    if n_cols == 2:
        return segment_datasets(base_name, matrix[:, 0], matrix[:, 1])

    # 判定是否为 (X1, Y1, X2, Y2...) 成对并列模式
    is_pairwise = False
    if n_cols >= 4 and n_cols % 2 == 0:
        col0 = matrix[:, 0]
        col1 = matrix[:, 1]
        col2 = matrix[:, 2]

        valid_mask = np.isfinite(col0) & np.isfinite(col1) & np.isfinite(col2)
        if np.sum(valid_mask) > 5:
            c0_v, c1_v, c2_v = col0[valid_mask], col1[valid_mask], col2[valid_mask]
            mean0, mean1, mean2 = np.mean(c0_v), np.mean(c1_v), np.mean(c2_v)

            diff2 = np.diff(c2_v)
            mono2 = max(np.sum(diff2 > 0), np.sum(diff2 < 0)) / max(len(diff2), 1)

            dist_to_x = abs(mean2 - mean0)
            dist_to_y = abs(mean2 - mean1)

            # 条件：第 2 列与第 0 列结合能均值接近，且显著异于第 1 列强度计数；或第 2 列具备显著的单调性
            if dist_to_x < dist_to_y or (mono2 > 0.80 and 0.0 <= mean2 <= 1500.0):
                is_pairwise = True

    if is_pairwise:
        n_pairs = n_cols // 2
        for i in range(n_pairs):
            cx = i * 2
            cy = i * 2 + 1
            letter = chr(65 + i) if i < 26 else f"{i+1}"

            if col_names and cy < len(col_names) and col_names[cy]:
                col_label = col_names[cy]
            else:
                col_label = f"通道 {letter} (列{cx+1}, 列{cy+1})"

            results.extend(segment_datasets(f"{base_name} - {col_label}", matrix[:, cx], matrix[:, cy]))
    else:
        # 共享结合能模式 (第 0 列为公共 X 轴，第 1 ~ n_cols-1 列均为 Y 轴)
        cx = 0
        for cy in range(1, n_cols):
            if col_names and cy < len(col_names) and col_names[cy]:
                col_label = col_names[cy]
            else:
                col_label = f"谱线 #{cy} (列1, 列{cy+1})"

            results.extend(segment_datasets(f"{base_name} - {col_label}", matrix[:, cx], matrix[:, cy]))

    return results


# ==============================================================================
# 2. 文本与剪贴板流式多数据块解析器
# ==============================================================================
def parse_instrument_text_stream(text_stream, default_source_name="文本数据"):
    lines = [line.rstrip() for line in text_stream.splitlines() if line.strip()]
    if not lines:
        return []

    datasets = []
    current_dataset_name = default_source_name
    current_headers = None
    data_rows = []

    def commit_current_block(name, headers, rows):
        if not rows:
            return []
        try:
            arr = np.array(rows, dtype=np.float64)
        except Exception:
            valid_rows = []
            for r in rows:
                try:
                    valid_rows.append([float(v) for v in r])
                except Exception:
                    continue
            if not valid_rows:
                return []
            min_len = min(len(r) for r in valid_rows)
            valid_rows = [r[:min_len] for r in valid_rows if len(r) >= min_len]
            arr = np.array(valid_rows, dtype=np.float64)

        return split_matrix_to_datasets(arr, base_name=name, col_names=headers)

    for line in lines:
        line_strip = line.strip()
        line_lower = line_strip.lower()

        # 1. 捕获多数据块标签行 (如 "Dataset Bi 4f:5(BC-18-04-2018)")
        if line_lower.startswith(("dataset", "region", "[region", "block", "spectrum:")):
            if data_rows:
                datasets.extend(commit_current_block(current_dataset_name, current_headers, data_rows))
                data_rows = []
                current_headers = None

            if ":" in line_strip:
                parts = line_strip.split(":", 1)
                prefix = parts[0].replace("[", "").replace("]", "").replace("Dataset", "").strip()
                suffix = parts[1].replace("[", "").replace("]", "").strip()
                current_dataset_name = f"{prefix} {suffix}".strip() if prefix else suffix
            else:
                current_dataset_name = line_strip.replace("[", "").replace("]", "").strip()
            continue

        # 2. 捕获表头列名行 (表头同时是数据块边界: 新表头出现即提交上一块)
        if any(k in line_lower for k in ["binding energy", "b.e.", "结合能", "binding", "kinetic energy", "be (ev)"]):
            if data_rows:
                datasets.extend(commit_current_block(current_dataset_name, current_headers, data_rows))
                data_rows = []
            delimiter = '\t' if '\t' in line_strip else (',' if ',' in line_strip else None)
            current_headers = [h.strip() for h in line_strip.split(delimiter) if h.strip()]
            continue

        # 3. 忽略仪器非数值元数据
        if any(meta in line_lower for meta in ["dwell time", "sweeps", "scan", "transmission", "cycle", "experiment", "source", "analyser"]):
            tokens = line_strip.split()
            try:
                [float(tok) for tok in tokens]
            except ValueError:
                continue

        # 4. 解析多列浮点数据行 (兼容制表符、逗号或空格)
        delimiter = '\t' if '\t' in line_strip else (',' if ',' in line_strip else None)
        tokens = [tok.strip() for tok in line_strip.split(delimiter) if tok.strip()]
        try:
            vals = [float(tok) for tok in tokens]
            if len(vals) >= 2:
                data_rows.append(vals)
        except ValueError:
            continue

    if data_rows:
        datasets.extend(commit_current_block(current_dataset_name, current_headers, data_rows))

    return dedupe_dataset_names(datasets)


# ==============================================================================
# 3. 纯数值矩阵解析器
# ==============================================================================
def parse_delimited_matrix(matrix, source_name="文本数据"):
    return split_matrix_to_datasets(matrix, base_name=source_name)


# ==============================================================================
# 4. 增强型 Excel 多通道解析器 (.xlsx / .xls)
# ==============================================================================
def parse_excel_file(file_path):
    datasets = []
    # 先整份读入内存再解析: pandas 会一直持有 Excel 文件句柄，Windows 下会导致该 .xlsx
    # 在程序退出前无法被删除/覆盖 (用户侧表现为"文件被占用")。
    with open(file_path, "rb") as fh:
        buffer = io.BytesIO(fh.read())
    excel_obj = pd.ExcelFile(buffer)

    for sheet_name in excel_obj.sheet_names:
        try:
            df_raw = pd.read_excel(excel_obj, sheet_name=sheet_name, header=None)
            if df_raw.empty:
                continue

            sheet_prefix = f"[{sheet_name}] " if len(excel_obj.sheet_names) > 1 else ""

            # 扫描表头主行
            header_row_idx = None
            max_scan = min(45, len(df_raw))

            for r_idx in range(max_scan):
                row_vals = [str(v).strip() for v in df_raw.iloc[r_idx].values if pd.notna(v)]
                row_str_lower = " ".join(row_vals).lower()
                if ("->" in row_str_lower or "-->" in row_str_lower) and len(row_vals) <= 2:
                    continue
                if any(k in row_str_lower for k in ["binding energ", "binding", "b.e.", "结合能", "be(ev)", "be (ev)"]):
                    header_row_idx = r_idx
                    break

            if header_row_idx is not None:
                data_start_idx = header_row_idx + 1
                unit_row_idx = None
                if data_start_idx < len(df_raw):
                    next_row_str = " ".join([str(v).strip().lower() for v in df_raw.iloc[data_start_idx].values if pd.notna(v)])
                    if any(u in next_row_str for u in ["ev", "counts", "cps", "c/s", "intensity", "a.u."]):
                        unit_row_idx = data_start_idx
                        data_start_idx += 1

                while data_start_idx < len(df_raw):
                    test_row = df_raw.iloc[data_start_idx].dropna()
                    if not test_row.empty:
                        try:
                            pd.to_numeric(test_row, errors='raise')
                            break
                        except ValueError:
                            data_start_idx += 1
                    else:
                        data_start_idx += 1

                n_cols = df_raw.shape[1]
                col_headers = []
                for c in range(n_cols):
                    h_val = str(df_raw.iloc[header_row_idx, c]).strip() if pd.notna(df_raw.iloc[header_row_idx, c]) else ""
                    if h_val.lower() == "nan": h_val = ""
                    u_val = ""
                    if unit_row_idx is not None:
                        u_candidate = str(df_raw.iloc[unit_row_idx, c]).strip() if pd.notna(df_raw.iloc[unit_row_idx, c]) else ""
                        if u_candidate.lower() != "nan": u_val = u_candidate

                    if h_val and u_val and (u_val.lower() not in h_val.lower()):
                        col_headers.append(f"{h_val} ({u_val})")
                    elif h_val:
                        col_headers.append(h_val)
                    elif u_val:
                        col_headers.append(u_val)
                    else:
                        col_headers.append(f"列{c+1}")

                data_df = df_raw.iloc[data_start_idx:].apply(pd.to_numeric, errors='coerce')

                # 定位结合能列
                be_col_indices = [
                    c for c in range(n_cols)
                    if any(k in col_headers[c].lower() for k in ["binding", "b.e.", "结合能", "be"])
                ]

                if len(be_col_indices) == 1:
                    # 单结合能多强度列广播
                    be_idx = be_col_indices[0]
                    x_series = data_df.iloc[:, be_idx]
                    for c in range(n_cols):
                        if c == be_idx: continue
                        y_series = data_df.iloc[:, c]
                        if (pd.notna(x_series) & pd.notna(y_series)).sum() >= 5:
                            col_label = col_headers[c]
                            is_raw = any(k in col_label.lower() for k in ["raw", "spectrum", "原始", "counts", "cps"])
                            tag = " [推荐拟合]" if is_raw and "m-cl" not in col_label.lower() else ""
                            seg_list = segment_datasets(f"{sheet_prefix}{col_label}{tag}", x_series, y_series)
                            if is_raw and "m-cl" not in col_label.lower():
                                datasets[0:0] = seg_list      # 原始谱优先，保持段内顺序
                            else:
                                datasets.extend(seg_list)
                elif len(be_col_indices) > 1:
                    # 多结合能成对分块
                    for idx, be_idx in enumerate(be_col_indices):
                        next_be = be_col_indices[idx + 1] if idx + 1 < len(be_col_indices) else n_cols
                        x_series = data_df.iloc[:, be_idx]
                        for c in range(be_idx + 1, next_be):
                            y_series = data_df.iloc[:, c]
                            if (pd.notna(x_series) & pd.notna(y_series)).sum() >= 5:
                                datasets.extend(
                                    segment_datasets(f"{sheet_prefix}{col_headers[c]}", x_series, y_series))
                else:
                    matrix = data_df.dropna(how='all').dropna(how='all', axis=1).to_numpy()
                    datasets.extend(split_matrix_to_datasets(matrix, base_name=f"{sheet_prefix}数据", col_names=col_headers))
            else:
                matrix = df_raw.apply(pd.to_numeric, errors='coerce').dropna(how='all').dropna(how='all', axis=1).to_numpy()
                datasets.extend(split_matrix_to_datasets(matrix, base_name=f"{sheet_prefix}数据"))

        except Exception:
            continue

    return dedupe_dataset_names(datasets)


# ==============================================================================
# 5. 外部调用接口 (干净的文本与 Excel 双轨分流)
# ==============================================================================
SUPPORTED_FILE_FILTER = (
    "所有支持格式 (*.xlsx *.xls *.txt *.dat *.csv);;"
    "Excel 工作簿 (*.xlsx *.xls);;"
    "文本/仪器导出数据 (*.txt *.dat *.csv);;"
    "All Files (*)"
)

# 文本编码候选 (latin1 放最后: 它对任意字节都"解码成功"，必须靠数值行校验兜底)
_TEXT_ENCODINGS = ("utf-8", "gbk", "big5", "latin1")


def _numeric_line_count(text, limit=200):
    """统计前若干行中"能解析出 ≥2 个数字"的行数，用于判断编码是否解对。"""
    count = 0
    for line in text.splitlines()[:limit]:
        tokens = line.replace(",", " ").split()
        if len(tokens) < 2:
            continue
        digits = 0
        for tok in tokens:
            try:
                float(tok)
                digits += 1
            except ValueError:
                pass
        if digits >= 2:
            count += 1
    return count


def decode_text_file(file_path, min_numeric_lines=3):
    """
    读取文本并判定其编码，返回 (text, encoding)。

    判定顺序: BOM 优先 (UTF-8 / UTF-16)，否则依次尝试 utf-8 → gbk → big5 → latin1，
    并要求解出的文本里确实存在数值数据行。此前 latin1 会把 UTF-16 文件"解成功"成乱码，
    所有行都解析不出数字，最终**静默返回空数据集**，用户完全查不到原因。
    """
    with open(file_path, "rb") as fh:
        raw = fh.read()

    if raw.startswith(b"\xef\xbb\xbf"):
        candidates = ("utf-8-sig",)
    elif raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        candidates = ("utf-16",)
    else:
        candidates = _TEXT_ENCODINGS

    attempts = []
    for enc in candidates:
        try:
            text = raw.decode(enc)
        except (UnicodeDecodeError, UnicodeError, LookupError) as exc:
            attempts.append(f"{enc}: 解码失败({type(exc).__name__})")
            continue
        if "\x00" in text:
            attempts.append(f"{enc}: 含空字符，判定非本编码")
            continue
        if _numeric_line_count(text) >= min_numeric_lines:
            return text, enc
        attempts.append(f"{enc}: 未识别出数值数据行")

    raise ValueError(
        "无法解析该文本文件：没有可用的字符编码，或文件中不含数值数据"
        f"（至少需 {min_numeric_lines} 行数字）。尝试过 → " + "; ".join(attempts))


def get_supported_file_filters():
    return SUPPORTED_FILE_FILTER

def import_datasets_from_file(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")
    ext = os.path.splitext(file_path)[1].lower()

    # 1. Excel 工作簿专有流
    if ext in ['.xlsx', '.xls']:
        return parse_excel_file(file_path)

    # 2. 文本类格式 (.txt, .dat, .csv 等) 专有流
    content, _encoding = decode_text_file(file_path)

    file_name = os.path.basename(file_path)
    return parse_instrument_text_stream(content, default_source_name=file_name)

def import_datasets_from_clipboard(text_content):
    return parse_instrument_text_stream(text_content, default_source_name="剪贴板数据")