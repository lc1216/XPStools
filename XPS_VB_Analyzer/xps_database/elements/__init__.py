"""
xps_database/elements/__init__.py - 动态元素模块聚合注册表
"""
from . import (
    # 碱金属、碱土金属与轻元素 (包含注入态 Ar)
    li, be, b, c, n, o, f, na, mg, al, si, p, s, cl, ar, k, ca,
    # 3d 过渡金属
    sc, ti, v, cr, mn, fe, co, ni, cu, zn,
    # 4d / 5d 重金属、半导体与卤素
    ga, ge, as_elem, se, br, rb, sr, y, zr, nb, mo, ru, rh, pd, ag, cd, indium, sn, sb, te, iodine, cs, ba,
    # 5d 贵金属与重金属
    hf, ta, w, re, os, ir, pt, au, hg, tl, pb, bi,
    # 完整镧系稀土元素系列
    la, ce, pr, nd, sm, eu, gd, tb, dy, ho, er, tm, yb, lu,
    # 锕系元素
    th, u
)

ALL_ELEMENT_MODULES = {
    # 周期表主族、轻元素与稀有气体注入项
    "Li": li, "Be": be, "B": b, "C": c, "N": n, "O": o, "F": f,
    "Na": na, "Mg": mg, "Al": al, "Si": si, "P": p, "S": s, "Cl": cl, "Ar": ar,
    "K": k, "Ca": ca,

    # 3d 过渡金属
    "Sc": sc, "Ti": ti, "V": v, "Cr": cr, "Mn": mn, "Fe": fe,
    "Co": co, "Ni": ni, "Cu": cu, "Zn": zn,

    # 4d / 5d 重金属、半导体与关键配位元素
    "Ga": ga, "Ge": ge, "As": as_elem, "Se": se, "Br": br, "Rb": rb, "Sr": sr,
    "Y": y, "Zr": zr, "Nb": nb, "Mo": mo, "Ru": ru, "Rh": rh, "Pd": pd,
    "Ag": ag, "Cd": cd, "In": indium, "Sn": sn, "Sb": sb, "Te": te,
    "I": iodine, "Cs": cs, "Ba": ba,

    # 5d 催化贵金属与重金属
    "Hf": hf, "Ta": ta, "W": w, "Re": re, "Os": os, "Ir": ir, "Pt": pt, "Au": au,
    "Hg": hg, "Tl": tl, "Pb": pb, "Bi": bi,

    # 镧系稀土全集 (La - Lu)
    "La": la, "Ce": ce, "Pr": pr, "Nd": nd, "Sm": sm, "Eu": eu,
    "Gd": gd, "Tb": tb, "Dy": dy, "Ho": ho, "Er": er, "Tm": tm, "Yb": yb, "Lu": lu,

    # 锕系元素
    "Th": th, "U": u,
}