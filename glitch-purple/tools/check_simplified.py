#!/usr/bin/env python3
"""Flag common simplified Chinese characters in documentation/data files.

This is a heuristic, not a converter. It only checks a conservative set of
characters that are unambiguously simplified in this project's context. It is
used to keep the Traditional Chinese docs consistent.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SIMPLIFIED = set(
    "这个为与学时间开关于问题说话语读书写听见现实际应该权设计图标确认将无"
    "敌杀伤击弹护灵风电龙兽坏错误试验证记录档备迁复杂简单双边户团队协沟讯联营销售"
    "买卖货币价钱铁术师习练级战识发从对给谁网页国过还进运动务员场长马鸟鱼车"
    "载许尔乐观觉览们闻创质变环优调节约构维财账资产业专会议讨论执报审规则条隐儿课库测输赢"
    "败胜负奖励贡献积极阶层础软线络钥匙锁镜签钟针贝见"
)

SUFFIXES = {".md", ".csv", ".yaml", ".yml", ".json", ".toml"}


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    total = 0
    for path in sorted(ROOT.rglob("*")):
        if path.suffix not in SUFFIXES:
            continue
        if any(part in {"node_modules", ".git", "Packages"} for part in path.parts):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(lines, start=1):
            hits = sorted({char for char in line if char in SIMPLIFIED})
            if not hits:
                continue
            total += 1
            relative = path.relative_to(ROOT)
            print(f"{relative}:{number}: {''.join(hits)}")
            print(f"  {line.strip()[:180]}")
    print(f"\n{total} line(s) with simplified characters")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
