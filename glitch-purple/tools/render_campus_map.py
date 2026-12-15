#!/usr/bin/env python3
"""Render the Season hand-drawn campus sketch as a pure-text map (boxes + lines).

Design notes (2026-12-06 revision):
- The campus wall is a rectangle that contains everything.
- The main building (學院大樓) sits centred in the campus; 外操場 is below it.
- Above the main building: boys' dorm | Hall | girls' dorm. The Hall is centred
  and touches the main building; the ground level has a door joining them.
- The small square on the main building's left wall is a hole to the outside
  (洞), not a window.
- 校門 is the main building's outer door; 大門 is the campus gate (spawn).

The map is drawn on a canvas of visual columns (CJK glyphs count as 2), so
boxes align in any monospace CJK renderer. It replaces the first ```text block
of docs/04-WORLD-ART.md and refreshes the reading notes below it.

Usage:
    python tools/render_campus_map.py            # rewrite the block in docs/04
    python tools/render_campus_map.py --check    # only print
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "04-WORLD-ART.md"


def width(text: str) -> int:
    return sum(2 if ord(char) > 0x2E80 else 1 for char in text)


class Canvas:
    def __init__(self, rows: int, cols: int) -> None:
        self.rows = rows
        self.cols = cols
        self.cells = [[" "] * cols for _ in range(rows)]

    def put(self, row: int, col: int, text: str) -> None:
        """Place text at (row, col); a CJK glyph occupies two cells."""
        if row < 0 or row >= self.rows:
            return
        x = col
        for char in text:
            span = 2 if ord(char) > 0x2E80 else 1
            if 0 <= x < self.cols:
                self.cells[row][x] = char
                if span == 2 and x + 1 < self.cols:
                    self.cells[row][x + 1] = ""
            x += span

    def box(self, top: int, left: int, bottom: int, right: int, double: bool = False) -> None:
        tl, tr, bl, br, hz, vt = (
            ("╔", "╗", "╚", "╝", "═", "║") if double else ("┌", "┐", "└", "┘", "─", "│")
        )
        self.put(top, left, tl + hz * (right - left - 1) + tr)
        for row in range(top + 1, bottom):
            self.put(row, left, vt)
            self.put(row, right, vt)
        self.put(bottom, left, bl + hz * (right - left - 1) + br)

    def lines(self) -> list[str]:
        out = []
        for cells in self.cells:
            text = "".join(cells).rstrip()
            if text:
                out.append(text)
        return out


def centered(text: str, left: int, right: int) -> int:
    """Left column that centres text inside the span left..right."""
    return left + max((right - left - width(text)) // 2, 0)


def build_map() -> list[str]:
    total = 68
    # Campus wall: leave a margin both sides; the gate sits on the south wall.
    L, R = 17, 62  # 46 columns wide

    c = Canvas(rows=26, cols=total)

    # Campus wall
    c.put(0, L, "┌" + "─" * (R - L - 1) + "┐")
    for row in range(1, 22):
        c.put(row, L, "│")
        c.put(row, R, "│")
    c.put(22, L, "└" + "─" * 20 + "  大   門  " + "─" * 15 + "┘")

    # Three top blocks (labels on row 3, walls close on row 4) so the text
    # stays inside its box even when the label is wider than the box.
    c.box(1, L + 1, 4, L + 14)
    c.box(1, L + 16, 4, L + 35)
    c.box(1, L + 37, 4, L + 44)
    c.put(3, centered("男  宿  舍", L + 2, L + 13), "男  宿  舍")
    c.put(3, centered("禮   堂", L + 17, L + 34), "禮   堂")
    c.put(3, centered("女  宿  舍", L + 38, L + 43), "女  宿  舍")

    # Main building: centred (L+5 .. L+40), directly under the Hall.
    c.box(6, L + 5, 18, L + 40, double=True)
    c.put(8, centered("學   院   大   樓", L + 6, L + 40), "學   院   大   樓")
    c.put(9, centered("（＝教學樓，5 層，樓層見 2.1）", L + 6, L + 40), "（＝教學樓，5 層，樓層見 2.1）")
    c.put(10, L + 6, " ┌──┐   ← 左牆的洞：連到外面")
    c.put(6, L + 16, "║")
    c.put(5, L + 17, "門：禮堂地面層連通大樓")

    # 校門 on the building's lower wall
    c.box(11, L + 14, 12, L + 23)
    c.put(11, L + 15, "校   門  ")
    c.put(11, L + 24, " ← 大樓往外的出入口")

    # Outdoor yard inside the campus, under the building
    c.put(20, centered("外   操   場", L + 1, R - 1), "外   操   場")
    c.put(21, centered("（訓練場：假人／靶／教官）", L + 1, R - 1), "（訓練場：假人／靶／教官）")

    # East wall opening (campus side), level with the main building
    c.put(11, R, ">")

    # Gate label under the south wall, then the spawn note outside the campus.
    c.put(23, centered("（大門：出生點）", L, R), "（大門：出生點）")

    header = [
        "=" * total,
        " " * centered("校   園   平   面   圖", 0, total) + "校   園   平   面   圖",
        " " * centered("（上＝北，下＝南，朝向未定）", 0, total) + "（上＝北，下＝南，朝向未定）",
        "=" * total,
    ]
    return header + c.lines()


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    lines = build_map()
    widths = [width(line) for line in lines]
    print(f"max width {max(widths)} cols")
    for line, cols in zip(lines, widths):
        print(f"{cols:3d} | {line}")
    if max(widths) > 72:
        print("\nWARNING: a line exceeds 72 columns")

    if "--check" in argv:
        return 0

    text = DOC.read_text(encoding="utf-8")
    pattern = re.compile(r"```text\n=+\n.*?\n```", re.S)
    if not pattern.search(text):
        print("map block not found in 04-WORLD-ART.md")
        return 1
    replacement = "```text\n" + "\n".join(lines) + "\n```"
    text = pattern.sub(lambda _: replacement, text, count=1)

    notes = [
        "**閱讀方式**",
        "",
        "- 外框是**校園圍牆**，南面中間開**大門**（出生點）。",
        "- **學院大樓在校園正中**；上方三棟各自獨立：**男宿舍｜禮堂｜女宿舍**，只有中間的**禮堂**貼著大樓。",
        "- 禮堂與大樓在**地面層有門相通**（圖上的 `║` 接點）。",
        "- 大樓左牆的小方塊是**連到外面的洞**（不是百葉窗、不是門）。",
        "- 大樓下緣的**校門**是往外的出入口；大樓下方是**外操場**（訓練場）。",
        "- 圍牆南面中間開**大門**，是大門＋出生點；東牆 `>` 是另一個開口（待確認用途）。",
        "",
        "**注意**",
        "",
        "- 廣場、圖書館：04 標為「暫時擱置」，先不畫入平面圖；許願祭壇的位置待定。",
        "- 「學院大樓」即 3.3 的教學樓；「禮堂」就是 3.3 所說的「地面連接著禮堂」那棟。",
        "- 這張圖是拓撲示意（誰在誰旁邊），不是尺寸圖；實際座標待 blockout 後回填。",
    ]
    notes_pattern = re.compile(r"\*\*閱讀方式\*\*\n.*?實際座標待 blockout 後回填。", re.S)
    if notes_pattern.search(text):
        text = notes_pattern.sub(lambda _: "\n".join(notes), text, count=1)

    DOC.write_text(text, encoding="utf-8")
    print(f"\nupdated {DOC.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
