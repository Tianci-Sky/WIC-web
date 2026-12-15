#!/usr/bin/env python3
"""Report visual width of each line in the first ```text block of a Markdown file.

CJK glyphs count as two columns, so aligned ASCII box diagrams can be checked.
Usage: python tools/check_ascii_block.py docs/04-WORLD-ART.md
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def width(text: str) -> int:
    return sum(2 if ord(char) > 0x2E80 else 1 for char in text)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    path = Path(sys.argv[1])
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"```text\n(.*?)```", text, re.S)
    if not blocks:
        print("no ```text block found")
        return 1
    for index, block in enumerate(blocks, start=1):
        lines = block.splitlines()
        widths = [width(line) for line in lines]
        print(f"block {index}: {len(lines)} lines, max {max(widths)} cols")
        for line, cols in zip(lines, widths):
            print(f"{cols:3d} | {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
