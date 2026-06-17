"""
PDF Export
──────────
Converts the markdown-formatted final report to a clean PDF
using ReportLab (free, no cloud needed).
"""
import os
import re
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable


EXPORT_DIR = os.path.join(os.path.dirname(__file__), "exports")


def export_pdf(task: str, report: str, critic_score: float, iterations: int) -> str:
    """
    Generate a PDF from the report markdown.
    Returns the path to the generated file.
    """
    os.makedirs(EXPORT_DIR, exist_ok=True)
    safe_name = re.sub(r"[^\w\s-]", "", task[:40]).strip().replace(" ", "_")
    filename = f"{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(EXPORT_DIR, filename)

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=0.75*inch, rightMargin=0.75*inch,
                            topMargin=0.75*inch, bottomMargin=0.75*inch)

    styles = getSampleStyleSheet()
    # Custom styles
    title_style = ParagraphStyle(
        "CustomTitle", parent=styles["Title"],
        fontSize=20, spaceAfter=6, textColor=colors.HexColor("#1a1a2e"),
    )
    h2_style = ParagraphStyle(
        "H2", parent=styles["Heading2"],
        fontSize=14, spaceBefore=16, spaceAfter=4,
        textColor=colors.HexColor("#16213e"),
    )
    h3_style = ParagraphStyle(
        "H3", parent=styles["Heading3"],
        fontSize=12, spaceBefore=10, spaceAfter=3,
        textColor=colors.HexColor("#0f3460"),
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["BodyText"],
        fontSize=10, leading=15, spaceAfter=6,
    )
    meta_style = ParagraphStyle(
        "Meta", parent=styles["Normal"],
        fontSize=9, textColor=colors.grey,
    )

    story = []

    # Title block
    story.append(Paragraph(task, title_style))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%B %d, %Y %H:%M')} | "
        f"Quality Score: {critic_score:.2f}/1.00 | "
        f"Refinement Iterations: {iterations}",
        meta_style,
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a1a2e")))
    story.append(Spacer(1, 12))

    # Process markdown lines
    for line in report.splitlines():
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 6))
            continue
        if stripped.startswith("## "):
            story.append(Paragraph(stripped[3:], h2_style))
        elif stripped.startswith("### "):
            story.append(Paragraph(stripped[4:], h3_style))
        elif stripped.startswith("# "):
            story.append(Paragraph(stripped[2:], h2_style))
        elif stripped.startswith(("- ", "* ")):
            story.append(Paragraph(f"• {stripped[2:]}", body_style))
        else:
            story.append(Paragraph(stripped, body_style))

    doc.build(story)
    print(f"📄 PDF exported: {filepath}")
    return filepath
