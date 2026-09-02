"""
xps_database/elements/__init__.py - 动态元素模块聚合注册表
"""
from . import (
    fe, ni, sn, bi, ce, cu, au, ca, v, mo, p, o, cs, gd, indium, sb, 
    c, y, s, si, sc, n, nb, cl, lu, b, mn
)

ALL_ELEMENT_MODULES = {
    "Fe": fe,
    "Ni": ni,
    "Sn": sn,
    "Bi": bi,
    "Ce": ce,
    "Cu": cu,
    "Au": au,
    "Ca": ca,
    "V": v,
    "Mo": mo,
    "P": p,
    "O": o,
    "Cs": cs,
    "Gd": gd,
    "In": indium,
    "Sb": sb,
    "C": c,
    "Y": y,
    "S": s,
    "Si": si,
    "Sc": sc,
    "N": n,
    "Nb": nb,
    "Cl": cl,
    "Lu": lu,
    "B": b,
    "Mn": mn,
}