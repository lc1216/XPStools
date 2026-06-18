import numpy as np

def load_xps_txt(file_path):
    """
    自适应解析XPS导出的txt文件
    """
    valid_lines = []
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line_str = line.strip()
                if not line_str:
                    continue
                parts = line_str.split()
                try:
                    float(parts[0]), float(parts[1])
                    valid_lines.append(line_str)
                except (ValueError, IndexError):
                    continue
        
        if not valid_lines:
            raise ValueError("文件中没有找到有效的两列数字数据。")
            
        data = np.loadtxt(valid_lines, dtype=float)
        be = data[:, 0]
        intensity = data[:, 1]
        
        # XPS 数据习惯：确保 BE 是降序排列（从大到小），方便后续滑动窗口索引
        if be[0] < be[-1]:
            be = be[::-1]
            intensity = intensity[::-1]
            
        valid_mask = ~np.isnan(be) & ~np.isnan(intensity)
        return be[valid_mask], intensity[valid_mask]
        
    except Exception as e:
        raise ValueError(f"数据解析失败: {str(e)}")


def calculate_vbm_residual(be, intensity, fit_width=1.0, search_range=(1.0, 5.0)):
    """
    残差评价驱动的自适应切线法：
    在给定的价带吸收区内移动固定宽度的窗口，寻找线性拟合残差平方和（SSR）最小的区间
    """
    # 1. 筛选主要的带边搜索区间（避开0~1eV的缺陷态/拖尾）
    search_mask = (be >= min(search_range)) & (be <= max(search_range))
    s_be = be[search_mask]
    
    if len(s_be) < 5:
        # 如果指定区间没数据，放宽到 0.5 ~ 5.0 eV
        search_mask = (be >= 0.5) & (be <= 5.0)
        s_be = be[search_mask]
        
    if len(s_be) < 5:
        return None, None, None, (0, 0)

    best_ssr = float('inf')
    best_fit_range = None
    best_k, best_b = None, None

    # 2. 滑动窗口扫描：以每个有效数据点作为窗口中心
    for center_be in s_be:
        start_be = center_be - fit_width / 2
        end_be = center_be + fit_width / 2
        
        # 截取当前窗口内的数据
        window_mask = (be >= start_be) & (be <= end_be)
        w_be = be[window_mask]
        w_intensity = intensity[window_mask]
        
        # 拟合区间内至少需要 4 个点以确保线性评价有效
        if len(w_be) < 4:
            continue
            
        # 线性拟合，并获取残差
        # full=True 返回: [0]系数, [1]残差平方和(SSR), [2]矩阵秩...
        res = np.polyfit(w_be, w_intensity, 1, full=True)
        k, b = res[0]
        
        if len(res[1]) > 0:
            ssr = res[1][0]
            
            # 【核心物理约束】：真正的价带边一定是大吸收下降沿。
            # 因为数据已被校准为BE降序（从大到小，如5->0 eV），随着BE降低，强度应随之降低，斜率k应为正。
            if k < 0: 
                continue
                
            # 寻找残差平方和最小的区间
            if ssr < best_ssr:
                best_ssr = ssr
                best_fit_range = (start_be, end_be)
                best_k, best_b = k, b

    # 3. 如果没找到，返回失败
    if best_fit_range == None:
        return None, None, None, (0, 0)

    # 4. 根据最优拟合参数计算 VBM (与基线 I=0 的交点)
    vbm = -best_b / best_k
    
    return vbm, best_k, best_b, best_fit_range

def generate_fit_line_data(be, vbm, k, b, fit_range):
    """
    根据拟合结果，生成一条与原始BE同等长度/密度的切线数据线
    为了美观，切线从拟合的最大BE开始，一直延伸到 VBM 之后一点点
    """
    fit_line_intensity = np.full_like(be, np.nan)
    
    # 定义切线显示的BE区间：从拟合的最大区间再往左探0.5eV，到VBM右侧(低BE)延伸0.5eV
    high_be_limit = max(fit_range) + 0.5
    low_be_limit = vbm - 0.5
    
    # 找出在这个切线显示区间内的所有 BE 点索引
    mask = (be <= high_be_limit) & (be >= low_be_limit)
    
    # 计算这些点对应的切线 Y 值
    fit_line_intensity[mask] = k * be[mask] + b
    
    return fit_line_intensity