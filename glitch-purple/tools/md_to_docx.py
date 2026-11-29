#!/usr/bin/env python3
"""Convert the Glitch Purple planning Markdown docs into .docx copies.

The Markdown files are copied, not moved. Each .md gets a sibling .docx in the
same folder (docs/00-INDEX.md -> docs/00-INDEX.docx).

Supported Markdown subset (chosen to match the existing docs):
- headings (#..######)
- paragraphs, hard line breaks (two trailing spaces)
- blockquotes (including nested "> - item" lists)
- fenced code blocks ("```" and bare "```text")
- bullet lists ("- "), task lists ("- [ ] "), numbered lists ("1. ")
- tables (header row + "|---|" separator row)
- inline: **bold**, `code`, [text](url), ***bold italic***

Rendering notes:
- CJK uses an explicit w:eastAsia font (Microsoft JhengHei); Latin body text
  uses Calibri.
- Table columns are weighted by visual width and laid out fixed; the font
  shrinks for tables with many columns so ids such as weapon.training_blade
  wrap at underscores instead of spilling out of the cell.
- Fenced code blocks are shaded, left-bordered Consolas paragraphs; a block
  that would overflow the page is set in a smaller size and reported.

Usage:
    python tools/md_to_docx.py              # convert every docs/*.md
    python tools/md_to_docx.py 02 07        # convert only those numbered files
    python tools/md_to_docx.py START-HERE   # convert by exact file stem
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"

BODY_FONT_LATIN = "Calibri"
BODY_FONT_CJK = "Microsoft JhengHei"
CODE_FONT = "Consolas"

ASCII_PAGE_W = 21.0
ASCII_PAGE_H = 29.7
MARGIN = 1.9
CONTENT_W_CM = ASCII_PAGE_W - 2 * MARGIN
USABLE_INCH = CONTENT_W_CM / 2.54

HEADING_PT = {0: 22, 1: 18, 2: 15, 3: 13.5, 4: 12.5, 5: 12, 6: 12}
HEADING_RGB = {
    0: RGBColor(0x3B, 0x1E, 0x6E),
    1: RGBColor(0x5B, 0x2C, 0xA8),
    2: RGBColor(0x2E, 0x2A, 0x4A),
    3: RGBColor(0x3A, 0x36, 0x5A),
}
CODE_BG = "F2F0F8"
QUOTE_BG = "EFEAF8"
TABLE_HEADER_BG = "3B1E6E"
TABLE_ALT_BG = "F7F5FC"

INLINE_RE = re.compile(
    r"(\*\*\*.+?\*\*\*)"  # bold italic
    r"|(\*\*.+?\*\*)"  # bold
    r"|(`[^`]+?`)"  # inline code
    r"|(\[[^\]]*\]\([^)]*\))"  # markdown link
)
LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")

BULLET_INDENTS = [Cm(0.0), Cm(0.45), Cm(0.9)]


# ---------------------------------------------------------------- helpers


def visual_width(text: str) -> int:
    """Rough width: a CJK glyph counts as two Latin columns."""
    return sum(2 if ord(char) > 0x2E80 else 1 for char in text)


def set_run_fonts(run, latin: str | None = None, cjk: str | None = None) -> None:
    latin = latin or BODY_FONT_LATIN
    cjk = cjk or BODY_FONT_CJK
    run.font.name = latin
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)
    rfonts.set(qn("w:eastAsia"), cjk)
    rfonts.set(qn("w:cs"), latin)


def set_paragraph_shading(paragraph, fill_hex: str) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    ppr.append(shd)


def set_paragraph_border(
    paragraph,
    color: str = "C24BFF",
    size: int = 18,
    bottom: bool = False,
) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(size))
    left.set(qn("w:space"), "8")
    left.set(qn("w:color"), color)
    pbdr.append(left)
    if bottom:
        edge = OxmlElement("w:bottom")
        edge.set(qn("w:val"), "single")
        edge.set(qn("w:sz"), "6")
        edge.set(qn("w:space"), "4")
        edge.set(qn("w:color"), "D8D2EC")
        pbdr.append(edge)
    ppr.append(pbdr)


def set_cell_background(cell, fill_hex: str) -> None:
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcpr.append(shd)


def make_run(paragraph, text: str, base_bold: bool = False, base_code: bool = False):
    run = paragraph.add_run(text)
    if base_bold:
        run.bold = True
    if base_code:
        set_run_fonts(run, CODE_FONT, CODE_FONT)
    else:
        set_run_fonts(run)
    return run


def add_inline(paragraph, text: str, base_bold: bool = False) -> None:
    position = 0
    for match in INLINE_RE.finditer(text):
        if match.start() > position:
            make_run(paragraph, text[position : match.start()], base_bold)
        token = match.group(0)
        if match.group(1):
            run = make_run(paragraph, token[3:-3], base_bold)
            run.bold = True
            run.italic = True
        elif match.group(2):
            run = make_run(paragraph, token[2:-2], base_bold)
            run.bold = True
        elif match.group(3):
            run = make_run(paragraph, token[1:-1], base_bold, base_code=True)
            run.font.size = Pt(10)
        else:
            label, target = LINK_RE.match(token).groups()
            run = make_run(paragraph, label if label else target, base_bold)
            run.underline = True
            run.font.color.rgb = RGBColor(0x3B, 0x1E, 0x6E)
            run.font.size = Pt(10)
        position = match.end()
    if position < len(text):
        make_run(paragraph, text[position:], base_bold)


def set_tight(paragraph) -> None:
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.line_spacing = 1.0


# ---------------------------------------------------------------- blocks


def add_heading(document: Document, level: int, text: str) -> None:
    size = HEADING_PT.get(min(level, 6), 12)
    style = {0: "Title", 1: "Heading 1", 2: "Heading 2"}.get(level, "Heading 3")
    paragraph = document.add_paragraph(style=style)
    if level == 3:
        paragraph.paragraph_format.space_before = Pt(10)
    add_inline(paragraph, text, base_bold=True)
    for text_run in paragraph.runs:
        text_run.font.size = Pt(size)
        text_run.font.color.rgb = HEADING_RGB.get(min(level, 3), HEADING_RGB[3])
        text_run.bold = True


def add_paragraph_block(document: Document, lines: list[str]) -> None:
    paragraph = document.add_paragraph()
    for index, line in enumerate(lines):
        add_inline(paragraph, line.strip())
        if index < len(lines) - 1:
            paragraph.add_run().add_break()


def add_quote_block(document: Document, lines: list[str]) -> None:
    for line in lines:
        stripped = line.strip()
        if not stripped:
            paragraph = document.add_paragraph()
            set_paragraph_shading(paragraph, QUOTE_BG)
            set_paragraph_border(paragraph)
            continue
        if stripped.startswith(("- ", "* ")):
            paragraph = document.add_paragraph(style="List Bullet")
            set_paragraph_shading(paragraph, QUOTE_BG)
            set_paragraph_border(paragraph)
            add_inline(paragraph, stripped[2:])
        else:
            paragraph = document.add_paragraph()
            set_paragraph_shading(paragraph, QUOTE_BG)
            set_paragraph_border(paragraph)
            add_inline(paragraph, stripped)
        for run in paragraph.runs:
            run.italic = True
            if not stripped.startswith(("- ", "* ")):
                run.font.color.rgb = RGBColor(0x33, 0x2E, 0x52)


def add_code_block(document: Document, lines: list[str], path: Path | None = None) -> None:
    """Render a fenced block as a left-bordered shaded box with Consolas text."""
    if not lines:
        lines = [""]
    longest = max(visual_width(line.expandtabs(4)) for line in lines)
    if longest <= 70:
        size = 9.0
    elif longest <= 92:
        size = 7.5
    else:
        size = 6.5
    if path is not None:
        print(f"  code block {path.name}: longest {longest} cols -> {size}pt")

    for index, line in enumerate(lines):
        paragraph = document.add_paragraph()
        fmt = paragraph.paragraph_format
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(0)
        fmt.line_spacing = 1.0
        fmt.left_indent = Cm(0.25)
        fmt.right_indent = Cm(0)
        set_paragraph_shading(paragraph, CODE_BG)
        if index == 0:
            fmt.space_before = Pt(4)
        if index == len(lines) - 1:
            fmt.space_after = Pt(8)
            set_paragraph_border(paragraph, color="C24BFF", size=18, bottom=True)
        else:
            set_paragraph_border(paragraph, color="C24BFF", size=18)
        run = paragraph.add_run(line.expandtabs(4))
        set_run_fonts(run, CODE_FONT, CODE_FONT)
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor(0x24, 0x1F, 0x3D)


def split_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    cells = re.split(r"(?<!\\)\|", body)
    return [cell.replace("\\|", "|").strip() for cell in cells]


def is_separator(line: str) -> bool:
    cells = split_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells)


def weights_of(header: list[str], rows: list[list[str]], min_weight: float = 6.0) -> list[float]:
    count = len(header)
    weights: list[float] = []
    for index in range(count):
        longest = visual_width(header[index])
        for row in rows:
            if index < len(row):
                longest = max(longest, visual_width(row[index]))
        weights.append(min(max(longest, min_weight), 58.0))
    # Give very wide columns a sub-linear share so narrow ones keep room.
    return [weight if weight < 16 else 16 + (weight - 16) ** 0.85 for weight in weights]


def table_font_pt(count: int, widths_cm: list[float], rows: list[list[str]]) -> float:
    base = 9.5 if count <= 4 else 9.0 if count <= 6 else 8.5
    longest_word = 0
    for row in rows:
        for cell in row:
            for word in re.split(r"[\s/，、（）()「」]+", cell):
                longest_word = max(longest_word, visual_width(word))
    narrow = min(widths_cm) * 28.35  # cm -> points
    if longest_word * base * 0.55 > narrow * 0.92:
        base -= 0.5
    return base


def set_table_borders(table) -> None:
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge_name in ("top", "left", "bottom", "right", "insideH", "insideV"):
        edge = OxmlElement(f"w:{edge_name}")
        edge.set(qn("w:val"), "single")
        edge.set(qn("w:sz"), "4")
        edge.set(qn("w:space"), "0")
        edge.set(qn("w:color"), "D8D2EC")
        borders.append(edge)
    tblpr.append(borders)


def add_table(document: Document, header: list[str], rows: list[list[str]]) -> None:
    count = len(header)
    document.add_paragraph().paragraph_format.space_after = Pt(2)
    widths = weights_of(header, rows)
    total = sum(widths)
    widths_cm = [weight / total * CONTENT_W_CM for weight in widths]
    font_pt = table_font_pt(count, widths_cm, rows)

    table = document.add_table(rows=1, cols=count)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table._tblPr.xpath("./w:tblLayout")[0].set(qn("w:type"), "fixed")
    set_table_borders(table)

    for index, name in enumerate(header):
        cell = table.rows[0].cells[index]
        cell.width = Cm(widths_cm[index])
        set_cell_background(cell, TABLE_HEADER_BG)
        paragraph = cell.paragraphs[0]
        set_tight(paragraph)
        add_inline(paragraph, name, base_bold=True)
        for run in paragraph.runs:
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            run.font.size = Pt(font_pt)
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    table.rows[0]._tr.get_or_add_trPr().append(repeat)

    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for index in range(count):
            text = row[index] if index < len(row) else ""
            cell = cells[index]
            cell.width = Cm(widths_cm[index])
            paragraph = cell.paragraphs[0]
            set_tight(paragraph)
            add_inline(paragraph, text)
            for run in paragraph.runs:
                run.font.size = Pt(font_pt)
            if row_index % 2 == 1:
                set_cell_background(cell, TABLE_ALT_BG)

    document.add_paragraph().paragraph_format.space_after = Pt(2)


def add_list_item(
    document: Document,
    text: str,
    indent: int = 0,
    ordered: bool = False,
    number: int | None = None,
) -> None:
    paragraph = document.add_paragraph(style="List Bullet" if not ordered else None)
    paragraph.paragraph_format.left_indent = BULLET_INDENTS[min(indent, 2)]
    paragraph.paragraph_format.first_line_indent = Cm(-0.4)
    paragraph.paragraph_format.space_after = Pt(2)
    task_match = re.match(r"^\[( |x|X)\]\s*(.*)$", text)
    if task_match:
        box = "[ ] " if task_match.group(1) == " " else "[X] "
        text = box + task_match.group(2)
    if ordered:
        marker = paragraph.add_run(f"{number if number is not None else 1}.\t")
        set_run_fonts(marker)
    add_inline(paragraph, text)


def add_hr(document: Document) -> None:
    paragraph = document.add_paragraph()
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "C9C4DE")
    pbdr.append(bottom)
    ppr.append(pbdr)


# ---------------------------------------------------------------- document


def configure_document(document: Document, highlight_url: str | None) -> None:
    section = document.sections[0]
    section.page_width = Cm(ASCII_PAGE_W)
    section.page_height = Cm(ASCII_PAGE_H)
    section.top_margin = Cm(MARGIN)
    section.bottom_margin = Cm(MARGIN)
    section.left_margin = Cm(MARGIN)
    section.right_margin = Cm(MARGIN)

    normal = document.styles["Normal"]
    normal.font.name = BODY_FONT_LATIN
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT_CJK)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.08

    for style_name, size, color in [
        ("Title", 22, "3B1E6E"),
        ("Heading 1", 18, "5B2CA8"),
        ("Heading 2", 15, "2E2A4A"),
    ]:
        style = document.styles[style_name]
        style.font.name = BODY_FONT_LATIN
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        rpr = style.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        rfonts.set(qn("w:eastAsia"), BODY_FONT_CJK)

    # A single editable highlight: the live website. Links are not embedded.
    if highlight_url:
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(10)
        label = paragraph.add_run("官方網站（可編輯文字）：")
        set_run_fonts(label)
        label.font.size = Pt(9)
        value = paragraph.add_run(highlight_url)
        set_run_fonts(value)
        value.font.size = Pt(9)
        value.bold = True
        value.font.color.rgb = RGBColor(0x3B, 0x1E, 0x6E)
        value.font.highlight_color = WD_COLOR_INDEX.YELLOW


def add_footer(document: Document, label: str) -> None:
    footer = document.sections[0].footer
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(f"GLITCH PURPLE · {label} · Wish Contract (WIC)")
    set_run_fonts(run)
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x8B, 0x86, 0xA8)


def convert(path: Path, highlight_url: str | None) -> Path:
    lines = path.read_text(encoding="utf-8").splitlines()
    document = Document()
    configure_document(document, highlight_url)

    code_lines: list[str] = []
    code_start = 0
    paragraph_lines: list[str] = []
    quote_lines: list[str] = []
    in_code = False

    def flush_paragraph() -> None:
        if paragraph_lines:
            add_paragraph_block(document, paragraph_lines)
            paragraph_lines.clear()

    def flush_quote() -> None:
        if quote_lines:
            add_quote_block(document, quote_lines)
            quote_lines.clear()

    index = 0
    while index < len(lines):
        raw = lines[index]
        line = raw.rstrip()
        stripped = line.strip()

        if in_code:
            if stripped.startswith("```"):
                add_code_block(document, code_lines, path)
                code_lines.clear()
                in_code = False
            else:
                code_lines.append(raw)
            index += 1
            continue

        flush_quote()

        if stripped.startswith("```"):
            flush_paragraph()
            in_code = True
            code_start = index + 1
            index += 1
            continue

        if stripped.startswith(">"):
            flush_paragraph()
            quote_lines.append(stripped[1:].lstrip())
            index += 1
            continue

        if not stripped:
            flush_paragraph()
            index += 1
            continue

        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            flush_paragraph()
            add_heading(document, len(heading.group(1)), heading.group(2).strip())
            index += 1
            continue

        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            flush_paragraph()
            add_hr(document)
            index += 1
            continue

        if stripped.startswith("|") and index + 1 < len(lines) and is_separator(lines[index + 1].strip()):
            flush_paragraph()
            header = split_row(stripped)
            rows: list[list[str]] = []
            cursor = index + 2
            while cursor < len(lines) and lines[cursor].strip().startswith("|"):
                rows.append(split_row(lines[cursor].strip()))
                cursor += 1
            add_table(document, header, rows)
            index = cursor
            continue

        list_match = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if list_match:
            flush_paragraph()
            indent = len(list_match.group(1).expandtabs(2))
            marker = list_match.group(2)
            text = list_match.group(3)
            ordered = marker not in {"-", "*"}
            add_list_item(
                document,
                text,
                indent=indent // 2,
                ordered=ordered,
                number=int(marker[:-1]) if ordered else None,
            )
            index += 1
            continue

        paragraph_lines.append(line)
        index += 1

    if in_code and code_lines:
        add_code_block(document, code_lines, path)
    if paragraph_lines:
        add_paragraph_block(document, paragraph_lines)
    if quote_lines:
        add_quote_block(document, quote_lines)

    add_footer(document, path.stem)
    document.core_properties.title = path.stem
    document.core_properties.author = "Wish Contract (WIC)"
    document.core_properties.subject = "Glitch Purple development plan"

    target = path.with_suffix(".docx")
    document.save(target)
    return target


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sources = sorted(DOCS_DIR.glob("*.md"))
    if argv:
        wanted = {arg.upper() for arg in argv}
        sources = [
            path
            for path in sources
            if path.name.split("-")[0] in wanted or path.stem.upper() in wanted
        ]
    if not sources:
        print("no matching docs found")
        return 1
    for path in sources:
        target = convert(path, "wishcontract.dpdns.org")
        print(f"{path.name} -> {target.name} ({target.stat().st_size // 1024} KB)")
    print(f"\nconverted {len(sources)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
