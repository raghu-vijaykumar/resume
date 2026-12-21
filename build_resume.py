#!/usr/bin/env python3
"""Build the PDF from the editable Markdown resume using ReportLab."""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, PageBreak, PageTemplate,
    Paragraph, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parent
INK = colors.HexColor('#172b3a')
ACCENT = colors.HexColor('#174e66')
CAREER_ACCENT = colors.HexColor('#0B6F66')
MUTED = colors.HexColor('#52616b')
RULE = colors.HexColor('#d5dee4')
FONT_DIR = Path(reportlab.__file__).resolve().parent / 'fonts'


def resolve_font_path(*candidates: str) -> str | None:
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return str(path)
    return None


calibri_regular = resolve_font_path(
    r'C:\Windows\Fonts\calibri.ttf',
    r'C:\Windows\Fonts\Calibri.ttf',
    str(FONT_DIR / 'calibri.ttf'),
)
calibri_bold = resolve_font_path(
    r'C:\Windows\Fonts\calibrib.ttf',
    r'C:\Windows\Fonts\Calibri Bold.ttf',
    str(FONT_DIR / 'calibrib.ttf'),
)
calibri_italic = resolve_font_path(
    r'C:\Windows\Fonts\calibrii.ttf',
    r'C:\Windows\Fonts\Calibri Italic.ttf',
    str(FONT_DIR / 'calibrii.ttf'),
)
calibri_bolditalic = resolve_font_path(
    r'C:\Windows\Fonts\calibriz.ttf',
    r'C:\Windows\Fonts\Calibri Bold Italic.ttf',
    str(FONT_DIR / 'calibriz.ttf'),
)

if calibri_regular:
    pdfmetrics.registerFont(TTFont('ResumeSans', calibri_regular))
    pdfmetrics.registerFont(TTFont('ResumeSans-Bold', calibri_bold or calibri_regular))
    pdfmetrics.registerFont(TTFont('ResumeSans-Italic', calibri_italic or calibri_regular))
    pdfmetrics.registerFont(TTFont('ResumeSans-BoldItalic', calibri_bolditalic or calibri_bold or calibri_regular))
else:
    pdfmetrics.registerFont(TTFont('ResumeSans', str(FONT_DIR / 'Vera.ttf')))
    pdfmetrics.registerFont(TTFont('ResumeSans-Bold', str(FONT_DIR / 'VeraBd.ttf')))
    pdfmetrics.registerFont(TTFont('ResumeSans-Italic', str(FONT_DIR / 'VeraIt.ttf')))
    pdfmetrics.registerFont(TTFont('ResumeSans-BoldItalic', str(FONT_DIR / 'VeraBI.ttf')))

pdfmetrics.registerFontFamily('ResumeSans', normal='ResumeSans', bold='ResumeSans-Bold',
                            italic='ResumeSans-Italic', boldItalic='ResumeSans-BoldItalic')


def inline(text: str) -> str:
    """Translate the small, intentional Markdown subset used by resume.md."""
    text = html.escape(text, quote=False)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',
                  lambda m: f'<link href="{html.escape(m[2], quote=True)}" color="#174e66">{m[1]}</link>', text)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)


def styles(font_size: float = 11.2) -> dict[str, ParagraphStyle]:
    base = dict(fontName='ResumeSans', fontSize=font_size, leading=13.5,
                textColor=INK, spaceAfter=2.4, splitLongWords=False)
    return {
        'body': ParagraphStyle('body', **base),
        'bullet': ParagraphStyle('bullet', **{**base, 'spaceAfter': 2.4},
                                leftIndent=9, firstLineIndent=-9),
        'name': ParagraphStyle('name', fontName='ResumeSans-Bold', fontSize=19.5,
                              leading=23.5, textColor=INK, spaceAfter=3, alignment=TA_CENTER),
        'headline': ParagraphStyle('headline', fontName='ResumeSans', fontSize=11.9,
                                  leading=15.5, textColor=ACCENT, spaceAfter=4, alignment=TA_CENTER),
        'contact': ParagraphStyle('contact', fontName='ResumeSans', fontSize=10.3,
                                 leading=12.8, textColor=MUTED, spaceAfter=2, alignment=TA_CENTER),
        'section': ParagraphStyle('section', fontName='ResumeSans-Bold', fontSize=11.9,
                                 leading=14.5, textColor=ACCENT, spaceBefore=8,
                                 spaceAfter=3, keepWithNext=True),
        'company': ParagraphStyle('company', fontName='ResumeSans-Bold', fontSize=11.9,
                                 leading=14.5, textColor=CAREER_ACCENT, spaceBefore=4,
                                 spaceAfter=0, keepWithNext=True),
        'role': ParagraphStyle('role', fontName='ResumeSans-Bold', fontSize=10.8,
                              leading=13.5, textColor=CAREER_ACCENT, spaceAfter=0,
                              keepWithNext=True),
        'right': ParagraphStyle('right', fontName='ResumeSans', fontSize=10.3,
                               leading=13.5, textColor=MUTED, alignment=TA_RIGHT),
    }


def header_row(text: str, kind: str, width: float, ss) -> Table:
    left, _, right = text.partition(' | ')
    right_width = 143 if kind == 'company' else 135
    table = Table([[Paragraph(inline(left), ss[kind]), Paragraph(inline(right), ss['right'])]],
                  colWidths=[width - right_width, right_width], hAlign='LEFT')
    table.setStyle(TableStyle([
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 2 if kind == 'company' else 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2 if kind == 'role' else 1),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    table.keepWithNext = True
    return table


def build(source: Path, output: Path, font_size: float = 11.2) -> None:
    # Use the same identity for the visible header, running footer and PDF metadata.
    lines = source.read_text(encoding='utf-8').splitlines()
    name = next((line.strip()[2:].strip() for line in lines if line.strip().startswith('# ')), '')
    if not name:
        raise ValueError('Expected a Markdown heading with the candidate name')
    # Keep the layout choice with the source so normal builds reproduce it.
    compact = '<!-- compact -->' in lines
    if compact:
        lines.remove('<!-- compact -->')
    ss = styles(9.4 if compact else font_size)
    if compact:
        for key in ('body', 'bullet'):
            ss[key].leading = 12.1
            ss[key].spaceAfter = 1.9
        for key in ('company', 'role', 'right', 'section'):
            ss[key].fontSize -= 1
            ss[key].leading = 12
        ss['section'].spaceBefore = 7
        ss['section'].spaceAfter = 2
        ss['name'].leading = 20
        ss['name'].spaceAfter = 0
        ss['headline'].spaceAfter = 0
    margin = 27 if compact else 38
    doc = BaseDocTemplate(str(output), pagesize=A4, leftMargin=margin, rightMargin=margin,
                          topMargin=22 if compact else 31, bottomMargin=14 if compact else 32, title=f'{name} - Resume',
                          author=name, subject='Resume')
    width = A4[0] - doc.leftMargin - doc.rightMargin

    def page(canvas, document):
        # A single sheet needs no running header or page number.
        if compact:
            return
        canvas.saveState()
        if document.page > 1:
            canvas.setFont('ResumeSans', 7.8)
            canvas.setFillColor(MUTED)
            canvas.drawString(doc.leftMargin, A4[1] - 20, f'{name} | Resume')
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.4)
        canvas.line(doc.leftMargin, 23, A4[0] - doc.rightMargin, 23)
        canvas.setFont('ResumeSans', 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(doc.leftMargin, 12, name)
        canvas.drawRightString(A4[0] - doc.rightMargin, 12, str(document.page))
        canvas.restoreState()

    frame = Frame(doc.leftMargin, doc.bottomMargin, width,
                  A4[1] - doc.topMargin - doc.bottomMargin,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates(PageTemplate(id='resume', frames=[frame], onPage=page))
    story = []
    role_block = []
    pending_company = None

    def flush_role():
        if role_block:
            # Headings stay with the first bullet; remaining bullets can flow across pages.
            story.extend(role_block)
            role_block.clear()

    in_header = True
    header_lines = 0
    company_seen = False
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        # Allow a deliberate break between employers without printing markup.
        if line == '<!-- pagebreak -->':
            flush_role()
            story.append(PageBreak())
            company_seen = False
        elif line == '---':
            story.append(Spacer(1, 3))
            story.append(HRFlowable(width='100%', thickness=1.1, color=ACCENT))
            story.append(Spacer(1, 8))
            in_header = False
        elif line.startswith('# '):
            story.append(Paragraph(inline(line[2:]), ss['name']))
        elif line.startswith('## '):
            flush_role()
            company_seen = False
            if in_header:
                story.append(Spacer(1, 3))
                story.append(HRFlowable(width='100%', thickness=1.1, color=ACCENT))
                in_header = False
            story.append(Paragraph(inline(line[3:]).upper(), ss['section']))
        elif line.startswith('### '):
            flush_role()
            pending_company = header_row(line[4:], 'company', width, ss)
            if company_seen:
                pending_company.spaceBefore = 7 if compact else 10
            company_seen = True
        elif line.startswith('#### '):
            flush_role()
            if pending_company is not None:
                role_block.append(pending_company)
                pending_company = None
            role_block.append(header_row(line[5:], 'role', width, ss))
        elif line.startswith('- '):
            target = role_block if role_block else story
            target.append(Paragraph('&#8226; ' + inline(line[2:]), ss['bullet']))
        else:
            if pending_company is not None:
                story.append(pending_company)
                pending_company = None
            kind = 'body'
            if in_header:
                kind = 'headline' if header_lines == 0 else 'contact'
                header_lines += 1
            story.append(Paragraph(inline(line), ss[kind]))
    flush_role()
    doc.build(story)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'resume.md')
    parser.add_argument('--output', type=Path, default=ROOT / 'raghu_vijaykumar.pdf')
    args = parser.parse_args()
    build(args.source, args.output)
    print(args.output)
