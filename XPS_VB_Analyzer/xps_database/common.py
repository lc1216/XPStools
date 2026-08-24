"""
xps_database/common.py - 通用线型函数、背景扣除算法与数学工具
"""
import numpy as np

def pseudo_voigt(x, pos, height, fwhm, eta=0.10):
    """通用 Pseudo-Voigt 峰形函数 (高斯与洛伦兹混合)"""
    sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
    gamma = fwhm / 2.0
    gauss = height * np.exp(-((x - pos) ** 2) / (2 * sigma ** 2))
    lorentz = height * (gamma ** 2) / ((x - pos) ** 2 + gamma ** 2)
    return (1 - eta) * gauss + eta * lorentz

def compute_iterative_shirley_bg(x, y, max_iters=30, tol=1e-5, window=7, bg_offset=0.0):
    """多重循环迭代 Shirley 背景扣除算法"""
    idx = np.argsort(x)
    x_s = x[idx]
    y_s = y[idx]
    
    w = max(1, min(window, len(y_s) // 4))
    l_val = np.mean(y_s[:w])
    r_val = np.mean(y_s[-w:])
    
    b_s = np.linspace(l_val, r_val, len(x_s))
    
    for _ in range(max_iters):
        b_old = b_s.copy()
        y_active = np.maximum(y_s - b_s, 0)
        cum = np.cumsum(y_active[::-1])[::-1]
        tot = cum[0]
        
        if tot > 0:
            b_s = r_val + (l_val - r_val) * (cum / tot)
        else:
            b_s = np.linspace(l_val, r_val, len(x_s))
            
        if np.max(np.abs(b_s - b_old)) < tol:
            break
            
    b_s += bg_offset
    bg = np.zeros_like(y)
    bg[idx] = b_s
    return bg

def get_trapz_func():
    """获取兼容不同 NumPy 版本的积分函数"""
    return getattr(np, 'trapezoid', getattr(np, 'trapz', None))