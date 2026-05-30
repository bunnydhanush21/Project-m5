#!/usr/bin/env python3
"""Generate a single PDF from all Project M5 audit markdown files."""

import os
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    PageBreak, Table, TableStyle, Preformatted
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

AUDIT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PDF = os.path.join(AUDIT_DIR, "PROJECT_M5_FORENSIC_AUDIT.pdf")

FILES_IN_ORDER = [
    ("COMMIT_INDEX.md",                "Index & Key Findings"),
    ("PROJECT_PROFILE.md",             "Repository Profile"),
    ("COMMIT_FORENSICS.md",            "Commit Forensics"),
    ("ARCHITECTURE_REGENERATED.md",    "Architecture Regenerated"),
    ("PERALA_ADAPTATION.md",           "Perala Adaptation"),
    ("SELF_EVOLUTION_ENGINE.md",       "Self-Evolution Engine"),
    ("TELEGRAM_INTELLIGENCE_V2.md",    "Telegram Intelligence V2"),
    ("LOCAL_M5_RUNTIME.md",            "Local M5 Runtime"),
    ("ANTIGRAVITY_EXECUTION_BLUEPRINT.md", "Antigravity Execution Blueprint"),
]

# ── Colour palette ──────────────────────────────────────────────────────────
C_DARK   = colors.HexColor("#0D1117")
C_ACCENT = colors.HexColor("#58A6FF")
C_GREEN  = colors.HexColor("#3FB950")
C_GREY   = colors.HexColor("#8B949E")
C_CODE   = colors.HexColor("#161B22")
C_WHITE  = colors.HexColor("#E6EDF3")
C_RULE   = colors.HexColor("#21262D")


def build_styles():
    base = getSampleStyleSheet()

    styles = {
        "cover_title": ParagraphStyle(
            "cover_title",
            fontName="Helvetica-Bold",
            fontSize=28,
            leading=34,
            textColor=C_WHITE,
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            fontName="Helvetica",
            fontSize=13,
            leading=18,
            textColor=C_ACCENT,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "cover_meta": ParagraphStyle(
            "cover_meta",
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=C_GREY,
            alignment=TA_CENTER,
            spaceAfter=2,
        ),
        "section_title": ParagraphStyle(
            "section_title",
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=26,
            textColor=C_ACCENT,
            spaceBefore=14,
            spaceAfter=6,
        ),
        "h1": ParagraphStyle(
            "h1",
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=22,
            textColor=C_WHITE,
            spaceBefore=12,
            spaceAfter=4,
        ),
        "h2": ParagraphStyle(
            "h2",
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=18,
            textColor=C_ACCENT,
            spaceBefore=10,
            spaceAfter=3,
        ),
        "h3": ParagraphStyle(
            "h3",
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=15,
            textColor=C_GREEN,
            spaceBefore=8,
            spaceAfter=2,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Helvetica",
            fontSize=9,
            leading=14,
            textColor=C_WHITE,
            spaceBefore=2,
            spaceAfter=2,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=C_WHITE,
            leftIndent=12,
            spaceBefore=1,
            spaceAfter=1,
            bulletIndent=4,
        ),
        "code": ParagraphStyle(
            "code",
            fontName="Courier",
            fontSize=8,
            leading=11,
            textColor=C_GREEN,
            backColor=C_CODE,
            leftIndent=8,
            rightIndent=8,
            spaceBefore=4,
            spaceAfter=4,
        ),
    }
    return styles


def escape_xml(text):
    """Escape characters that break ReportLab XML parser."""
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    return text


def md_inline(text, style_name="body"):
    """Convert simple inline markdown (**bold**, `code`) to ReportLab XML."""
    # Bold
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    # Italic (single *)
    text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
    # Inline code — render in Courier green
    text = re.sub(r'`([^`]+)`',
                  r'<font name="Courier" color="#3FB950">\1</font>', text)
    return text


def parse_md_to_flowables(md_text, styles):
    flowables = []
    lines = md_text.splitlines()
    in_code = False
    code_lines = []
    table_lines = []
    in_table = False

    i = 0
    while i < len(lines):
        line = lines[i]

        # ── Code block ──────────────────────────────────────────────────────
        if line.strip().startswith("```"):
            if not in_code:
                in_code = True
                code_lines = []
            else:
                in_code = False
                code_text = "\n".join(code_lines)
                flowables.append(
                    Preformatted(code_text, styles["code"])
                )
                flowables.append(Spacer(1, 4))
                code_lines = []
            i += 1
            continue

        if in_code:
            code_lines.append(line)
            i += 1
            continue

        # ── Table rows ───────────────────────────────────────────────────────
        if line.strip().startswith("|"):
            table_lines.append(line)
            i += 1
            continue
        else:
            if table_lines:
                tbl = render_md_table(table_lines, styles)
                if tbl:
                    flowables.append(tbl)
                    flowables.append(Spacer(1, 6))
                table_lines = []

        stripped = line.strip()

        if not stripped:
            flowables.append(Spacer(1, 4))
            i += 1
            continue

        # ── Headings ─────────────────────────────────────────────────────────
        if stripped.startswith("#### "):
            text = escape_xml(stripped[5:])
            flowables.append(Paragraph(md_inline(text), styles["h3"]))
        elif stripped.startswith("### "):
            text = escape_xml(stripped[4:])
            flowables.append(Paragraph(md_inline(text), styles["h3"]))
        elif stripped.startswith("## "):
            text = escape_xml(stripped[3:])
            flowables.append(Paragraph(md_inline(text), styles["h2"]))
        elif stripped.startswith("# "):
            text = escape_xml(stripped[2:])
            flowables.append(Paragraph(text, styles["h1"]))

        # ── Horizontal rule ───────────────────────────────────────────────────
        elif stripped.startswith("---"):
            flowables.append(HRFlowable(width="100%", thickness=0.5,
                                        color=C_RULE, spaceAfter=4))

        # ── Bullet list ───────────────────────────────────────────────────────
        elif stripped.startswith("- ") or stripped.startswith("* "):
            text = escape_xml(stripped[2:])
            flowables.append(
                Paragraph("• " + md_inline(text), styles["bullet"])
            )

        # ── Numbered list ─────────────────────────────────────────────────────
        elif re.match(r'^\d+\.\s', stripped):
            text = escape_xml(re.sub(r'^\d+\.\s', '', stripped))
            flowables.append(
                Paragraph(md_inline(text), styles["bullet"])
            )

        # ── Normal paragraph ──────────────────────────────────────────────────
        else:
            text = escape_xml(stripped)
            flowables.append(Paragraph(md_inline(text), styles["body"]))

        i += 1

    # flush any trailing table
    if table_lines:
        tbl = render_md_table(table_lines, styles)
        if tbl:
            flowables.append(tbl)

    return flowables


def render_md_table(lines, styles):
    """Convert markdown table lines to a ReportLab Table."""
    rows = []
    for line in lines:
        if re.match(r'^\|[-| :]+\|$', line.strip()):
            continue  # separator row
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)

    if len(rows) < 1:
        return None

    max_cols = max(len(r) for r in rows)
    # Pad rows to same width
    padded = [r + [""] * (max_cols - len(r)) for r in rows]

    # Convert to Paragraph objects
    para_rows = []
    for ri, row in enumerate(padded):
        st = styles["h3"] if ri == 0 else styles["body"]
        para_row = [Paragraph(escape_xml(c), st) for c in row]
        para_rows.append(para_row)

    col_width = (A4[0] - 40*mm) / max_cols

    tbl = Table(para_rows, colWidths=[col_width] * max_cols, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0),  colors.HexColor("#1C2128")),
        ("BACKGROUND",  (0, 1), (-1, -1), C_CODE),
        ("TEXTCOLOR",   (0, 0), (-1, 0),  C_ACCENT),
        ("TEXTCOLOR",   (0, 1), (-1, -1), C_WHITE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_CODE, colors.HexColor("#161B22")]),
        ("GRID",        (0, 0), (-1, -1), 0.3, C_RULE),
        ("VALIGN",      (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING",(0, 0), (-1, -1), 4),
        ("TOPPADDING",  (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING",(0, 0),(-1, -1), 3),
    ]))
    return tbl


def on_page(canvas, doc):
    """Header/footer on every page."""
    canvas.saveState()
    w, h = A4

    # Top strip
    canvas.setFillColor(colors.HexColor("#0D1117"))
    canvas.rect(0, h - 14*mm, w, 14*mm, fill=1, stroke=0)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(C_ACCENT)
    canvas.drawString(20*mm, h - 9*mm, "PROJECT M5 — FORENSIC AUDIT")
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(C_GREY)
    canvas.drawRightString(w - 20*mm, h - 9*mm, "CONFIDENTIAL · 2026-05-30")

    # Bottom strip
    canvas.setFillColor(colors.HexColor("#0D1117"))
    canvas.rect(0, 0, w, 10*mm, fill=1, stroke=0)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(C_GREY)
    canvas.drawCentredString(w / 2, 3.5*mm, f"Page {doc.page}")

    canvas.restoreState()


def build_cover(styles):
    flowables = []
    flowables.append(Spacer(1, 40*mm))
    flowables.append(Paragraph("PROJECT M5", styles["cover_title"]))
    flowables.append(Paragraph("Evidence-Based GitHub Forensic Audit", styles["cover_sub"]))
    flowables.append(Spacer(1, 8*mm))
    flowables.append(HRFlowable(width="60%", thickness=1, color=C_ACCENT,
                                hAlign="CENTER", spaceAfter=8))
    flowables.append(Spacer(1, 6*mm))

    meta_lines = [
        "Repository: bunnydhanush21/Project-m5",
        "Auditor: Claude Code (Sonnet 4.6) via GitHub MCP + direct file analysis",
        "Generated: 2026-05-30",
        "Classification: CONFIDENTIAL",
    ]
    for line in meta_lines:
        flowables.append(Paragraph(line, styles["cover_meta"]))

    flowables.append(Spacer(1, 12*mm))
    flowables.append(HRFlowable(width="80%", thickness=0.5, color=C_RULE,
                                hAlign="CENTER", spaceAfter=6))
    flowables.append(Spacer(1, 6*mm))

    summary = (
        "AI Bravo is a production-grade, local-only, autonomous AI trading workstation "
        "for a single operator, running natively on a MacBook Pro M5. "
        "This audit package covers 35 commits, 25+ source files, 6 design waves, "
        "and 8 specialist intelligence modules."
    )
    flowables.append(Paragraph(summary, styles["cover_meta"]))
    flowables.append(PageBreak())
    return flowables


def main():
    styles = build_styles()
    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=A4,
        topMargin=18*mm,
        bottomMargin=14*mm,
        leftMargin=20*mm,
        rightMargin=20*mm,
        title="Project M5 Forensic Audit",
        author="Claude Code (Sonnet 4.6)",
        subject="Evidence-Based GitHub Forensic Audit",
    )

    story = []
    story += build_cover(styles)

    for filename, section_label in FILES_IN_ORDER:
        fpath = os.path.join(AUDIT_DIR, filename)
        if not os.path.exists(fpath):
            print(f"  SKIP (not found): {filename}")
            continue

        print(f"  Processing: {filename}")

        # Section divider page marker (title strip)
        story.append(Paragraph(section_label, styles["section_title"]))
        story.append(HRFlowable(width="100%", thickness=1, color=C_ACCENT,
                                spaceAfter=6))

        with open(fpath, "r", encoding="utf-8") as f:
            md = f.read()

        story += parse_md_to_flowables(md, styles)
        story.append(PageBreak())

    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"\nPDF written: {OUTPUT_PDF}")
    size_kb = os.path.getsize(OUTPUT_PDF) // 1024
    print(f"Size: {size_kb} KB")


if __name__ == "__main__":
    main()
