"""Builds report/Business_Insight_Report.pdf from report/insights.md and images/ (run after eda.py)."""
import re
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, KeepTogether
from PIL import Image as PILImage

NAVY = colors.HexColor("#1f3a5f")
ss = getSampleStyleSheet()
title = ParagraphStyle("t", parent=ss["Title"], textColor=NAVY, fontSize=24, leading=28, spaceAfter=6)
sub = ParagraphStyle("s", parent=ss["Normal"], textColor=colors.HexColor("#5a6372"), fontSize=11, spaceAfter=14)
h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=NAVY, fontSize=14, spaceBefore=12, spaceAfter=6)
body = ParagraphStyle("b", parent=ss["Normal"], fontSize=10, leading=14, spaceAfter=5)
bullet = ParagraphStyle("bl", parent=body, leftIndent=14, bulletIndent=2)

def fmt(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return t.replace("`", "")

def img(path, width=7.0 * inch):
    w, h = PILImage.open(path).size
    return Image(path, width=width, height=width * h / w)

def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 8); c.setFillColor(colors.grey)
    c.drawString(0.7 * inch, 0.45 * inch, "Superstore Sales EDA | Data Analyst Intern Project 1")
    c.drawRightString(letter[0] - 0.7 * inch, 0.45 * inch, f"Page {d.page}"); c.restoreState()

lines = open("report/insights.md", encoding="utf-8").read().splitlines()
story = [Paragraph("Business Insight Report", title),
         Paragraph("Superstore Sales: Exploratory Data Analysis | Python, Pandas, Matplotlib", sub),
         img("images/00_kpis.png")]
seen_dashboard = False
for ln in lines:
    if not ln.strip() or ln.startswith("# "):
        continue
    if ln.startswith("**Scope") or ln.startswith("**Totals") or ln.startswith("**Tools"):
        story.append(Paragraph(fmt(ln), body))
    elif ln.startswith("## "):
        story.append(Paragraph(fmt(ln[3:]), h2))
        if ln.startswith("## Executive") is False and ln.startswith("## Finding") is False:
            pass
    elif ln.startswith("- "):
        story.append(Paragraph(fmt(ln[2:]), bullet, bulletText="\u2022"))
    elif ln.startswith("**Evidence:**"):
        pics = re.findall(r"`(images/[^`]+)`", ln)
        for p in pics[:2]:
            story.append(Spacer(1, 4)); story.append(img(p, 6.6 * inch))
        story.append(Spacer(1, 6))
    else:
        story.append(Paragraph(fmt(ln), body))
    if ln.startswith("- Nov") or (ln.startswith("- ") and "generate" in ln and "sales" in ln and not seen_dashboard and "Executive" not in ln and "weakest region" in ln):
        story.append(Spacer(1, 6)); story.append(img("images/18_dashboard.png", 7.0 * inch)); seen_dashboard = True

SimpleDocTemplate("report/Business_Insight_Report.pdf", pagesize=letter, leftMargin=.7*inch, rightMargin=.7*inch,
                  topMargin=.7*inch, bottomMargin=.8*inch, title="Business Insight Report: Superstore Sales",
                  author="Data Analyst Intern").build(story, onFirstPage=footer, onLaterPages=footer)
print("PDF written")
