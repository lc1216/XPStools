"""
xps_line_shapes.py - XPS 光电子能谱线型函数库 (同级独立模块)
包含：对称伪 Voigt (SGL/GL)、非对称金属拖尾峰 (AGL/LF)、数值卷积 Voigt、纯高斯、纯洛伦兹。
"""
import numpy as np
from scipy.special import voigt_profile


# ==============================================================================
# 1. 基础线型数学模型
# ==============================================================================

def gaussian_peak(x, pos, height, fwhm):
    """纯高斯线型 (Gaussian, 代表仪器高斯分辨率与热展宽)"""
    sigma = fwhm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    return height * np.exp(-((x - pos) ** 2) / (2.0 * max(sigma, 1e-6) ** 2))


def lorentzian_peak(x, pos, height, fwhm):
    """纯洛伦兹线型 (Lorentzian, 代表内层空穴本征寿命展宽)"""
    gamma = fwhm / 2.0
    return height / (1.0 + ((x - pos) / max(gamma, 1e-6)) ** 2)


def symmetric_pseudo_voigt(x, pos, height, fwhm, eta=0.30):
    """
    对称伪 Voigt 线型 (Symmetric Pseudo-Voigt / SGL / GL)
    默认推荐：高斯与洛伦兹线性加权组合 (默认洛伦兹占比 eta = 30%)
    适用于：聚阴离子化合物、金属氧化物、半导体及主族官能团等绝大多数常规 XPS 分峰
    """
    g = gaussian_peak(x, pos, height, fwhm)
    l = lorentzian_peak(x, pos, height, fwhm)
    return (1.0 - eta) * g + eta * l


# 为兼容旧版代码保留别名
pseudo_voigt = symmetric_pseudo_voigt


def asymmetric_pseudo_voigt(x, pos, height, fwhm, eta=0.30, asym=0.18):
    """
    非对称伪 Voigt 线型 (Asymmetric Pseudo-Voigt / AGL)
    在高结合能端 (x > pos) 引入非对称传导电子微激发拖尾算子
    适用于：共轭石墨化碳 (sp2 C=C)、零价金属单质 (Fe0, Pt0, Mo0, In0, Nb0 等)
    """
    y_sym = symmetric_pseudo_voigt(x, pos, height, fwhm, eta=eta)
    diff = x - pos
    tail_modifier = np.where(
        diff > 0,
        1.0 + asym * (diff / (fwhm + 1e-6)) ** 2 / (1.0 + (diff / (2.0 * fwhm + 1e-6)) ** 2),
        1.0
    )
    return y_sym * tail_modifier


def true_voigt(x, pos, height, fwhm):
    """
    真实数值卷积 Voigt 峰 (True Convolution Voigt Profile)
    基于 Faddeeva 误差函数对高斯仪器展宽 (70%) 与洛伦兹寿命展宽 (30%) 执行严格解析卷积
    适用于：高能量分辨率单色化 XPS 基础物理解析与线宽严格解离
    """
    sigma = (fwhm * 0.70) / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    gamma = (fwhm * 0.30) / 2.0
    v = voigt_profile(x - pos, max(sigma, 1e-6), max(gamma, 1e-6))
    v_max = voigt_profile(0.0, max(sigma, 1e-6), max(gamma, 1e-6))
    return height * (v / max(v_max, 1e-12))


# ==============================================================================
# 2. 峰形函数注册表与调度入口
# ==============================================================================

AVAILABLE_LINE_SHAPES = {
    "Symmetric Pseudo-Voigt (对称伪 Voigt, 默认推荐)": symmetric_pseudo_voigt,
    "Asymmetric Pseudo-Voigt (非对称拖尾, sp2碳/金属)": asymmetric_pseudo_voigt,
    "True Convolution Voigt (真实解析卷积 Voigt)": true_voigt,
    "Pure Gaussian (纯高斯线型)": gaussian_peak,
    "Pure Lorentzian (纯洛伦兹线型)": lorentzian_peak,
}

DEFAULT_LINE_SHAPE_NAME = "Symmetric Pseudo-Voigt (对称伪 Voigt, 默认推荐)"


def get_line_shape_func(name):
    """根据名称安全获取对应的峰形函数"""
    return AVAILABLE_LINE_SHAPES.get(name, symmetric_pseudo_voigt)