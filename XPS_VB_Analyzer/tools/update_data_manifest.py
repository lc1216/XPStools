# -*- coding: utf-8 -*-
"""生成/更新物种清单快照 xps_database/data/manifest.json。

清单是"归档快照"：记录每个元素当时有哪些物种 key。tests/test_database_data_integrity.py
会用它发现**无意的**物种增删改名；**有意的变更**请运行本脚本并 review manifest 的 diff。

用法:
    python tools/update_data_manifest.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from xps_database import ALL_ELEMENT_MODULES  # noqa: E402

OUT = os.path.join(ROOT, "xps_database", "data", "manifest.json")


def build_manifest():
    return {
        "_note": "物种清单快照（归档快照）。用于发现物种被无意增删/改名；"
                 "有意变更请运行 python tools/update_data_manifest.py 并 review 本文件 diff。",
        "species_total": sum(len(m.SPECIES_DEFINITIONS) for m in ALL_ELEMENT_MODULES.values()),
        "elements": {sym: sorted(mod.SPECIES_DEFINITIONS)
                     for sym, mod in sorted(ALL_ELEMENT_MODULES.items())},
    }


def main():
    payload = build_manifest()
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    print(f"已写入 {os.path.relpath(OUT, ROOT)}: "
          f"{len(payload['elements'])} 个元素 / {payload['species_total']} 个物种")
    return 0


if __name__ == "__main__":
    sys.exit(main())
