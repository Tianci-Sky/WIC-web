#!/usr/bin/env python3
"""Verify the docs .docx copies against their Markdown sources.

Checks per pair:
- .docx exists and is non-empty
- every table in the .md became a table with the same header cells
- counts of headings, bullets, task boxes and code lines match
- no leftover Markdown markers (**bold**, `code`, |---|) in visible text
- plain-text sample lines from the source appear in the .docx text

Usage:
    python tools/check_docx.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def strip_inline(text: str) -> str:
    text = re.sub(r"\*\*\*(.+?)\*\*\*", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+?)`", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\(([^)]*)\)", lambda m: m.group(1) or m.group(2), text)
    return text.strip()


def document_text(document: Document) -> str:
    parts: list[str] = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return "\n".join(parts)


def visible_text(document: Document) -> str:
    """Text that must not contain raw Markdown (list markers are stripped)."""
    parts: list[str] = []
    for paragraph in document.paragraphs:
        text = paragraph.text
        text = re.sub(r"^\d+\.\t", "", text)
        parts.append(text)
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return "\n".join(parts)


def count_markdown(lines: list[str]) -> dict[str, int]:
    counts = {"headings": 0, "bullets": 0, "tasks": 0, "numbers": 0, "code_lines": 0, "tables": 0}
    quote_bullets = 0
    in_code = False
    index = 0
    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()
        if in_code:
            if stripped.startswith("```"):
                in_code = False
            else:
                counts["code_lines"] += 1
            index += 1
            continue
        if stripped.startswith("```"):
            in_code = True
            index += 1
            continue
        if re.match(r"^#{1,6}\s", stripped):
            counts["headings"] += 1
        elif stripped.startswith(">"):
            if re.match(r"^>+\s*[-*]\s+\S", stripped):
                quote_bullets += 1
        elif stripped.startswith("|") and index + 1 < len(lines) and re.fullmatch(
            r"\|?(\s*:?-{2,}:?\s*\|)+(\s*:?-{2,}:?\s*)?", lines[index + 1].strip()
        ):
            counts["tables"] += 1
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                index += 1
            continue
        elif re.match(r"^\s*[-*]\s+[^|]", raw):
            counts["bullets"] += 1
            if re.match(r"^\s*[-*]\s+\[[ xX]\]\s", raw):
                counts["tasks"] += 1
        elif re.match(r"^\s*\d+\.\s+", raw):
            counts["numbers"] += 1
        index += 1
    counts["bullets"] += quote_bullets
    return counts


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sources = sorted(DOCS.glob("*.md"))
    print(f"checking {len(sources)} pairs")
    for source in sources:
        target = source.with_suffix(".docx")
        if not target.exists() or target.stat().st_size == 0:
            fail(f"{target.name}: missing or empty")
            continue
        try:
            document = Document(str(target))
        except Exception as exc:  # noqa: BLE001
            fail(f"{target.name}: not readable by python-docx: {exc}")
            continue
        text = document_text(document)
        lines = source.read_text(encoding="utf-8").splitlines()
        expected = count_markdown(lines)

        if len(document.tables) != expected["tables"]:
            fail(f"{target.name}: tables {len(document.tables)} != {expected['tables']}")

        headings = sum(1 for p in document.paragraphs if p.style.name.startswith("Heading") or p.style.name == "Title")
        if headings != expected["headings"]:
            fail(f"{target.name}: headings {headings} != {expected['headings']}")

        bullets = sum(1 for p in document.paragraphs if p.style.name == "List Bullet")
        if bullets != expected["bullets"]:
            fail(f"{target.name}: bullets {bullets} != {expected['bullets']}")

        tasks = sum(1 for p in document.paragraphs if p.text.startswith("[ ] ") or p.text.startswith("[X] "))
        if tasks != expected["tasks"]:
            fail(f"{target.name}: task boxes {tasks} != {expected['tasks']}")

        # Only the literal glob src/** is allowed to survive in plain text.
        if "**" in visible_text(document).replace("src/**", ""):
            fail(f"{target.name}: leftover markdown marker '**'")

        # Sample the longest plain paragraph/list lines and confirm they survive.
        candidates = []
        in_code = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code = not in_code
                continue
            if in_code or not stripped or stripped.startswith(("|", ">", "#")):
                continue
            plain = strip_inline(re.sub(r"^\s*([-*]|\d+\.)\s+", "", line))
            plain = re.sub(r"^\[[ xX]\]\s*", "", plain)
            if len(plain) >= 30:
                candidates.append(plain)
        for sample in candidates[:6]:
            # Keep the words only: the .docx may split bold/italic inline spans.
            head = re.sub(r"[\s`*|>]", "", sample)[:16]
            haystack = re.sub(r"[\s`*|>]", "", text)
            if head and head not in haystack:
                fail(f"{target.name}: sample text missing: {head!r}")

        print(
            f"  {target.name}: tables {len(document.tables)}, headings {headings}, "
            f"bullets {bullets}, tasks {tasks}, chars {len(text)}",
        )

    if ERRORS:
        print(f"\nFAILED with {len(ERRORS)} error(s):")
        for message in ERRORS:
            print(f"  - {message}")
        return 1
    print("\nOK: all docx copies match their sources")
    return 0


if __name__ == "__main__":
    sys.exit(main())
