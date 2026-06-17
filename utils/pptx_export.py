"""
PowerPoint (.pptx) Export
───────────────────────────
Converts the research report into a clean slide deck.
Uses python-pptx (pure Python, free).

Install: pip install python-pptx
"""
import os
import re
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

EXPORT_DIR = os.path.join(os.path.dirname(__file__), "..", "exports")

# Theme colors
C_DARK   = RGBColor(0x1a, 0x1a, 0x2e)
C_MID    = RGBColor(0x16, 0x21, 0x3e)
C_ACCENT = RGBColor(0x58, 0xa6, 0xff)
C_WHITE  = RGBColor(0xff, 0xff, 0xff)
C_MUTED  = RGBColor(0x8b, 0x94, 0x9e)
C_GREEN  = RGBColor(0x3f, 0xb9, 0x50)


def _add_text_box(slide, text, left, top, width, height,
                  font_size=18, bold=False, color=None, align=PP_ALIGN.LEFT, wrap=True):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color or C_DARK
    return txBox


def _fill_bg(slide, prs, color: RGBColor):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _parse_sections(report: str):
    """Split report into (heading, bullets) tuples."""
    sections = []
    current_heading = "Overview"
    current_bullets = []

    for line in report.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("## ") or stripped.startswith("# "):
            if current_bullets:
                sections.append((current_heading, current_bullets[:]))
            current_heading = stripped.lstrip("#").strip()
            current_bullets = []
        elif stripped.startswith("### "):
            current_bullets.append(f"▸ {stripped[4:]}")
        elif stripped.startswith(("- ", "* ")):
            current_bullets.append(stripped[2:])
        elif re.match(r"^\d+\. ", stripped):
            current_bullets.append(re.sub(r"^\d+\. ", "", stripped))
        else:
            if len(stripped) > 20:
                current_bullets.append(stripped)

    if current_bullets:
        sections.append((current_heading, current_bullets))

    return sections


def export_pptx(task: str, report: str, critic_score: float, iterations: int,
                fact_check_stats: dict = None) -> str:
    os.makedirs(EXPORT_DIR, exist_ok=True)
    safe = re.sub(r"[^\w\s-]", "", task[:40]).strip().replace(" ", "_")
    filename = f"{safe}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
    filepath = os.path.join(EXPORT_DIR, filename)

    prs = Presentation()
    prs.slide_width  = Inches(13.33)
    prs.slide_height = Inches(7.5)

    W = prs.slide_width
    H = prs.slide_height
    blank = prs.slide_layouts[6]   # completely blank

    # ── Slide 1: Title ──────────────────────────────────────────────────
    slide = prs.slides.add_slide(blank)
    _fill_bg(slide, prs, C_DARK)

    # Accent bar
    bar = slide.shapes.add_shape(1, Inches(0), Inches(3.2), Inches(13.33), Inches(0.06))
    bar.fill.solid(); bar.fill.fore_color.rgb = C_ACCENT
    bar.line.fill.background()

    _add_text_box(slide, task, Inches(1), Inches(1.5), Inches(11), Inches(1.6),
                  font_size=36, bold=True, color=C_WHITE, align=PP_ALIGN.LEFT)

    _add_text_box(slide,
                  f"AI Research Agent  ·  Score: {critic_score:.2f}/1.00  ·  {iterations} iterations  ·  {datetime.now().strftime('%b %d, %Y')}",
                  Inches(1), Inches(3.5), Inches(11), Inches(0.5),
                  font_size=13, color=C_MUTED)

    if fact_check_stats and fact_check_stats.get("total", 0) > 0:
        s = fact_check_stats
        _add_text_box(slide,
                      f"✓ Fact-checked: {s['total']} issues patched ({s['high']}H / {s['medium']}M / {s['low']}L)",
                      Inches(1), Inches(4.1), Inches(11), Inches(0.4),
                      font_size=12, color=C_GREEN)

    # ── Content Slides ───────────────────────────────────────────────────
    sections = _parse_sections(report)
    MAX_BULLETS_PER_SLIDE = 6

    for heading, bullets in sections:
        # Split long sections across multiple slides
        chunks = [bullets[i:i+MAX_BULLETS_PER_SLIDE] for i in range(0, max(len(bullets),1), MAX_BULLETS_PER_SLIDE)]
        for ci, chunk in enumerate(chunks):
            slide = prs.slides.add_slide(blank)
            _fill_bg(slide, prs, RGBColor(0xf6, 0xf8, 0xfa))

            # Left accent stripe
            stripe = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.08), H)
            stripe.fill.solid(); stripe.fill.fore_color.rgb = C_ACCENT
            stripe.line.fill.background()

            # Heading
            h_label = heading if ci == 0 else f"{heading} (cont.)"
            _add_text_box(slide, h_label, Inches(0.3), Inches(0.25), Inches(12.7), Inches(0.8),
                          font_size=24, bold=True, color=C_MID)

            # Divider
            div = slide.shapes.add_shape(1, Inches(0.3), Inches(1.1), Inches(12.7), Inches(0.03))
            div.fill.solid(); div.fill.fore_color.rgb = C_ACCENT
            div.line.fill.background()

            # Bullets
            y = Inches(1.25)
            for bullet in chunk:
                text = f"•  {bullet}" if not bullet.startswith("▸") else bullet
                _add_text_box(slide, text, Inches(0.5), y, Inches(12.4), Inches(0.8),
                              font_size=15, color=C_DARK)
                y += Inches(0.85)

    # ── Final Slide: Thank You ───────────────────────────────────────────
    slide = prs.slides.add_slide(blank)
    _fill_bg(slide, prs, C_MID)

    _add_text_box(slide, "Thank You", Inches(1), Inches(2.5), Inches(11), Inches(1),
                  font_size=40, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    _add_text_box(slide, f"Report generated by AI Research Agent  ·  {datetime.now().strftime('%B %Y')}",
                  Inches(1), Inches(3.8), Inches(11), Inches(0.5),
                  font_size=14, color=C_MUTED, align=PP_ALIGN.CENTER)

    prs.save(filepath)
    print(f"📊 PPTX exported: {filepath}")
    return filepath
