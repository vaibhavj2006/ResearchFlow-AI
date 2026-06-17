"""
Word Document (.docx) Export
─────────────────────────────
Generates a professional Word document from the research report.
Uses python-docx (pure Python, no Node.js needed).

Install: pip install python-docx
"""
import os
import re
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

EXPORT_DIR = os.path.join(os.path.dirname(__file__), "..", "exports")


def _set_heading_color(run, hex_color: str):
    run.font.color.rgb = RGBColor(
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16),
    )


def _add_horizontal_rule(doc):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "1a1a2e")
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def export_docx(task: str, report: str, critic_score: float, iterations: int,
                fact_check_stats: dict = None) -> str:
    os.makedirs(EXPORT_DIR, exist_ok=True)
    safe = re.sub(r"[^\w\s-]", "", task[:40]).strip().replace(" ", "_")
    filename = f"{safe}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    filepath = os.path.join(EXPORT_DIR, filename)

    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Title
    title = doc.add_heading(task, level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in title.runs:
        run.font.size = Pt(22)
        _set_heading_color(run, "1a1a2e")

    # Metadata line
    meta = doc.add_paragraph()
    meta.add_run(
        f"Generated: {datetime.now().strftime('%B %d, %Y')}  |  "
        f"Quality Score: {critic_score:.2f}/1.00  |  "
        f"Iterations: {iterations}"
    ).font.color.rgb = RGBColor(0x88, 0x87, 0x80)
    meta.runs[0].font.size = Pt(9)

    if fact_check_stats and fact_check_stats.get("total", 0) > 0:
        s = fact_check_stats
        fc = doc.add_paragraph()
        fc.add_run(
            f"Fact-check: {s['total']} issues patched  "
            f"({s['high']} high / {s['medium']} medium / {s['low']} low)"
        ).font.color.rgb = RGBColor(0x63, 0x38, 0x06)
        fc.runs[0].font.size = Pt(9)

    _add_horizontal_rule(doc)
    doc.add_paragraph()

    # Process report markdown
    for line in report.splitlines():
        stripped = line.strip()
        if not stripped:
            doc.add_paragraph()
            continue

        if stripped.startswith("## "):
            h = doc.add_heading(stripped[3:], level=2)
            for run in h.runs:
                _set_heading_color(run, "16213e")
        elif stripped.startswith("### "):
            h = doc.add_heading(stripped[4:], level=3)
            for run in h.runs:
                _set_heading_color(run, "0f3460")
        elif stripped.startswith("# "):
            h = doc.add_heading(stripped[2:], level=1)
            for run in h.runs:
                _set_heading_color(run, "1a1a2e")
        elif stripped.startswith(("- ", "* ")):
            p = doc.add_paragraph(stripped[2:], style="List Bullet")
            p.runs[0].font.size = Pt(11)
        elif re.match(r"^\d+\. ", stripped):
            text = re.sub(r"^\d+\. ", "", stripped)
            p = doc.add_paragraph(text, style="List Number")
            p.runs[0].font.size = Pt(11)
        else:
            p = doc.add_paragraph(stripped)
            p.runs[0].font.size = Pt(11) if p.runs else None

    doc.save(filepath)
    print(f"📝 DOCX exported: {filepath}")
    return filepath
