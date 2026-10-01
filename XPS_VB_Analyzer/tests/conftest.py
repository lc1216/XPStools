# -*- coding: utf-8 -*-
"""pytest 引导: 让 tests/ 目录下的测试能 import 到项目根目录的模块。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("MPLBACKEND", "Agg")
