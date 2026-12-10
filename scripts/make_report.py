"""Dựng báo cáo Word từ docs/bao_cao_du_an.md.

Chạy: python -m scripts.make_report  → media/bao_cao_CK11.docx
Chỉ hỗ trợ phần Markdown mà báo cáo dùng: tiêu đề #/##/###, đoạn văn,
gạch đầu dòng, bảng, ảnh, khối mã, `mã` và **đậm** trong dòng.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "bao_cao_du_an.md"
OUTPUT = ROOT / "media" / "bao_cao_CK11.docx"
FONT = "Times New Roman"
INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")


def set_font(run, size=None, bold=None, mono=False):
    name = "Consolas" if mono else FONT
    run.font.name = name
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def add_inline(paragraph, text, size=13):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**"):
            set_font(paragraph.add_run(part[2:-2]), size, bold=True)
        elif part.startswith("`"):
            set_font(paragraph.add_run(part[1:-1]), size - 1, mono=True)
        else:
            set_font(paragraph.add_run(part), size)


def shade(cell, fill="D9E2F3"):
    props = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    props.append(shd)


def add_table(doc, rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(set(c) <= set("-: ") for c in r)]
    table = doc.add_table(rows=len(cells), cols=len(cells[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(cells):
        for j, text in enumerate(row[: len(cells[0])]):
            cell = table.cell(i, j)
            para = cell.paragraphs[0]
            add_inline(para, text.replace("<br>", "; "), 11)
            if i == 0:
                shade(cell)
                for run in para.runs:
                    run.bold = True
    doc.add_paragraph()


def cover(doc):
    lines = [
        ("ĐẠI HỌC QUỐC GIA HÀ NỘI", 13, True),
        ("TRƯỜNG ĐẠI HỌC VIỆT NHẬT", 13, True),
        ("", 13, False),
        ("BÁO CÁO DỰ ÁN NHÓM CUỐI KỲ", 18, True),
        ("Học phần: CSE3051 – Các công cụ trong AI", 14, False),
        ("", 13, False),
        ("ĐỀ TÀI CK11", 14, True),
        ("TRỢ LÝ SOẠN THẢO VÀ KIỂM TRA THỂ THỨC", 16, True),
        ("VĂN BẢN HÀNH CHÍNH (VĂN THƯ AI)", 16, True),
        ("", 13, False),
        ("Giảng viên: TS. Nguyễn Văn Tánh", 14, False),
        ("", 13, False),
        ("Nhóm thực hiện:", 14, True),
        ("Nguyễn Minh Đức – 23110158 (Trưởng nhóm)", 14, False),
        ("Nguyễn Hữu Huy Hoàng – 23110339", 14, False),
        ("Cao Vũ Khương Duy – 23110163", 14, False),
        ("", 13, False),
        ("", 13, False),
        ("Hà Nội, tháng 12 năm 2026", 13, False),
    ]
    for text, size, bold in lines:
        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(para.add_run(text), size, bold)
    doc.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)


def build(source=SOURCE, output=OUTPUT):
    doc = Document()
    for section in doc.sections:
        section.page_width, section.page_height = Mm(210), Mm(297)
        section.top_margin = section.bottom_margin = Mm(20)
        section.left_margin, section.right_margin = Mm(30), Mm(15)
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = FONT, Pt(13)
    normal.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    cover(doc)

    lines = source.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            add_table(doc, block)
            continue
        if line.startswith("```"):
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                para = doc.add_paragraph()
                set_font(para.add_run(lines[i]), 10, mono=True)
                para.paragraph_format.space_after = Pt(0)
                i += 1
        elif match := re.match(r"!\[(.*)\]\((.*)\)", line):
            image = (source.parent / match.group(2)).resolve()
            if image.exists():
                doc.add_picture(str(image), width=Mm(150))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                cap = doc.add_paragraph()
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = cap.add_run(match.group(1))
                set_font(run, 11)
                run.italic = True
        elif match := re.match(r"(#{1,3}) (.*)", line):
            level = len(match.group(1))
            heading = doc.add_heading(level=level)
            if level == 1:
                heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_font(heading.add_run(match.group(2)), {1: 16, 2: 14, 3: 13}[level], True)
            for run in heading.runs:
                run.font.color.rgb = RGBColor(0, 0, 0)
        elif line.startswith("- "):
            add_inline(doc.add_paragraph(style="List Bullet"), line[2:])
        elif line.strip():
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline(para, line)
        i += 1
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)
    return output


if __name__ == "__main__":
    print(build())
