---
name: geo-report-pdf
description: Generate a professional PDF report from GEO audit data using ReportLab. Creates a polished, client-ready PDF with score gauges, bar charts, platform readiness visualizations, color-coded tables, and prioritized action plans.
version: 2.0.0
author: geo-seo-claude
tags: [geo, pdf, report, client-deliverable, professional]
---

# GEO PDF Report Generator

## Overview

This skill generates a professional, visually polished PDF report from GEO audit data. The PDF includes score gauges, bar charts, platform readiness visualizations, color-coded tables, and a prioritized action plan -- ready to deliver directly to clients. For advanced PDF features and additional examples, see REFERENCE.md.

## Quick Start

The project includes a complete PDF generation script at `scripts/generate_pdf_report.py`. The standard workflow:

```python
# The script handles everything: gauges, charts, tables, cover page, action plan
python scripts/generate_pdf_report.py /tmp/geo-audit-data.json "GEO-REPORT-BrandName.pdf"
```

## Prerequisites

### Required Library: ReportLab

```bash
pip install reportlab
```

Verify installation:
```python
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
print("ReportLab ready")
```

### Optional Libraries (for reading/extracting from existing PDFs)

```bash
pip install pypdf        # Read, merge, split PDFs
pip install pdfplumber   # Extract text and tables with layout
```

## Python Libraries Reference

### reportlab - Create PDFs (Primary Tool)

**IMPORTANT**: Never use Unicode subscript/superscript characters in ReportLab PDFs. The built-in fonts do not include these glyphs, causing them to render as solid black boxes. Use ReportLab's XML markup tags instead:

```python
# WRONG - renders as black boxes:
text = "H2O"  # Using Unicode subscript

# CORRECT - use <sub> and <super> tags in Paragraph objects:
from reportlab.platypus import Paragraph
from reportlab.lib.styles import getSampleStyleSheet
styles = getSampleStyleSheet()
chemical = Paragraph("H<sub>2</sub>O", styles['Normal'])
squared = Paragraph("x<super>2</super> + y<super>2</super>", styles['Normal'])
```

#### Basic PDF Creation
```python
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

c = canvas.Canvas("hello.pdf", pagesize=letter)
width, height = letter

c.drawString(100, height - 100, "Hello World!")
c.line(100, height - 140, 400, height - 140)
c.save()
```

#### Multi-Page Reports with Platypus
```python
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.lib.colors import HexColor

doc = SimpleDocTemplate("report.pdf", pagesize=letter,
                        topMargin=55, bottomMargin=55,
                        leftMargin=50, rightMargin=50)
styles = getSampleStyleSheet()
story = []

title = Paragraph("Report Title", styles['Title'])
story.append(title)
story.append(Spacer(1, 12))

body = Paragraph("Body text content here.", styles['Normal'])
story.append(body)
story.append(PageBreak())

story.append(Paragraph("Page 2", styles['Heading1']))
story.append(Paragraph("Content for page 2", styles['Normal']))

doc.build(story)
```

#### Professional Tables with Styling
```python
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

data = [
    ['Component', 'Score', 'Weight', 'Weighted'],
    ['AI Citability', '62/100', '25%', '15.5'],
    ['Brand Authority', '78/100', '20%', '15.6'],
]

table = Table(data, colWidths=[200, 80, 60, 80])
table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 9),
    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
    ('FONTSIZE', (0, 1), (-1, -1), 9),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8f9fa")]),
    ('TOPPADDING', (0, 0), (-1, -1), 6),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ('RIGHTPADDING', (0, 0), (-1, -1), 8),
]))
```

#### Custom Drawing Objects (Gauges, Charts)
```python
from reportlab.graphics.shapes import Drawing, Circle, String, Rect
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.lib.colors import HexColor

# Score gauge
def create_score_gauge(score, width=120, height=120):
    d = Drawing(width, height)
    d.add(Circle(width/2, height/2, 50, fillColor=HexColor("#f8f9fa"), strokeColor=None))
    color = HexColor("#00b894") if score >= 80 else HexColor("#0984e3") if score >= 60 else HexColor("#fdcb6e") if score >= 40 else HexColor("#d63031")
    d.add(Circle(width/2, height/2, 45, fillColor=color, strokeColor=None))
    d.add(Circle(width/2, height/2, 35, fillColor=HexColor("#ffffff"), strokeColor=None))
    d.add(String(width/2, height/2 + 5, str(score),
                 fontSize=24, fontName='Helvetica-Bold',
                 fillColor=HexColor("#2d3436"), textAnchor='middle'))
    d.add(String(width/2, height/2 - 12, "/100",
                 fontSize=10, fontName='Helvetica',
                 fillColor=HexColor("#636e72"), textAnchor='middle'))
    return d

# Bar chart
def create_bar_chart(data, labels, width=400, height=200):
    d = Drawing(width, height)
    chart = VerticalBarChart()
    chart.x = 60
    chart.y = 30
    chart.height = height - 60
    chart.width = width - 80
    chart.data = [data]
    chart.categoryAxis.categoryNames = labels
    chart.categoryAxis.labels.fontSize = 8
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = 100
    chart.valueAxis.valueStep = 20
    chart.bars[0].strokeColor = None
    d.add(chart)
    return d
```

#### Header/Footer on Every Page
```python
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, lightgrey
from datetime import datetime

def header_footer(canvas, doc):
    canvas.saveState()
    # Header line
    canvas.setStrokeColor(HexColor("#0f3460"))
    canvas.setLineWidth(2)
    canvas.line(50, letter[1] - 40, letter[0] - 50, letter[1] - 40)
    # Header text
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(HexColor("#636e72"))
    canvas.drawString(50, letter[1] - 35, "GEO-SEO Analysis Report")
    # Footer
    canvas.setStrokeColor(lightgrey)
    canvas.setLineWidth(0.5)
    canvas.line(50, 40, letter[0] - 50, 40)
    canvas.setFont('Helvetica', 8)
    canvas.drawString(50, 28, f"Generated {datetime.now().strftime('%B %d, %Y')}")
    canvas.drawRightString(letter[0] - 50, 28, f"Page {doc.page}")
    canvas.drawCentredString(letter[0] / 2, 28, "Confidential")
    canvas.restoreState()

# Usage: doc.build(elements, onFirstPage=header_footer, onLaterPages=header_footer)
```

### pypdf - Read, Merge, Split PDFs

```python
from pypdf import PdfReader, PdfWriter

# Read
reader = PdfReader("document.pdf")
print(f"Pages: {len(reader.pages)}")
text = "".join(page.extract_text() for page in reader.pages)

# Merge
writer = PdfWriter()
for pdf_file in ["doc1.pdf", "doc2.pdf"]:
    reader = PdfReader(pdf_file)
    for page in reader.pages:
        writer.add_page(page)
with open("merged.pdf", "wb") as output:
    writer.write(output)

# Password protect
writer.encrypt("userpassword", "ownerpassword")
```

### pdfplumber - Text and Table Extraction

```python
import pdfplumber

with pdfplumber.open("document.pdf") as pdf:
    for page in pdf.pages:
        text = page.extract_text()
        tables = page.extract_tables()
        for table in tables:
            for row in table:
                print(row)
```

## GEO Report JSON Schema

The PDF generation script expects JSON data in this structure:

```json
{
    "url": "https://example.com",
    "brand_name": "Example Company",
    "date": "2026-02-18",
    "geo_score": 65,
    "scores": {
        "ai_citability": 62,
        "brand_authority": 78,
        "content_eeat": 74,
        "technical": 72,
        "schema": 45,
        "platform_optimization": 59
    },
    "platforms": {
        "Google AI Overviews": 68,
        "ChatGPT": 62,
        "Perplexity": 55,
        "Gemini": 60,
        "Bing Copilot": 50
    },
    "executive_summary": "A 4-6 sentence summary of the audit findings...",
    "findings": [
        {
            "severity": "critical",
            "title": "Finding Title",
            "description": "Description of the finding and its impact."
        }
    ],
    "quick_wins": [
        "Action item 1",
        "Action item 2"
    ],
    "medium_term": [
        "Action item 1",
        "Action item 2"
    ],
    "strategic": [
        "Action item 1",
        "Action item 2"
    ],
    "crawler_access": {
        "GPTBot": {"platform": "ChatGPT", "status": "Allowed", "recommendation": "Keep allowed"},
        "ClaudeBot": {"platform": "Claude", "status": "Blocked", "recommendation": "Unblock for visibility"}
    }
}
```

## Complete Workflow

When the user runs this skill, follow this exact sequence:

### Step 1: Check for Existing Audit Data

Look for recent GEO audit reports in the current directory and `geo-audit-data/`:
- `GEO-CLIENT-REPORT.md`
- `GEO-AUDIT-REPORT.md`
- Any `GEO-*.md` or `GEO-*.json` files from a recent audit
- JSON files in `geo-audit-data/` directory

### Step 2: If No Audit Data Exists

Tell the user to run `/geo-audit <url>` first, then come back for the PDF.

### Step 3: If Audit Data Exists

Parse the markdown/JSON report to extract:
- Overall GEO score
- Category scores (citability, brand authority, content/E-E-A-T, technical, schema, platform)
- Platform readiness scores (Google AIO, ChatGPT, Perplexity, Gemini, Bing Copilot)
- AI crawler access status
- Key findings with severity levels
- Quick wins, medium-term, and strategic action items
- Executive summary

### Step 4: Build JSON and Write to Temp File

Structure all data into the JSON schema above. Write to a temp file:

```bash
# On Windows use a temp path in the project directory
cat > /tmp/geo-audit-data.json << 'EOF'
{ ... audit JSON data ... }
EOF
```

### Step 5: Ensure ReportLab Is Installed

```bash
pip install reportlab 2>/dev/null || pip3 install reportlab 2>/dev/null
```

### Step 6: Generate the PDF

```bash
python scripts/generate_pdf_report.py /tmp/geo-audit-data.json "GEO-REPORT-BrandName.pdf"
```

If the script is not found at `scripts/generate_pdf_report.py`, generate the PDF inline using the ReportLab patterns documented above. Build the report with these sections:

1. **Cover Page** -- Brand name, URL, date, overall GEO score with visual gauge
2. **Executive Summary** -- Key findings and top recommendations
3. **Score Breakdown** -- Table and bar chart of all 6 scoring categories
4. **AI Platform Readiness** -- Horizontal bar chart per platform with scores
5. **AI Crawler Access** -- Color-coded table (green=allowed, red=blocked)
6. **Key Findings** -- Severity-coded findings list (critical/high/medium/low)
7. **Prioritized Action Plan** -- Quick wins, medium-term, and strategic initiatives
8. **Appendix** -- Methodology, data sources, and glossary

### Step 7: Report Success

Tell the user where the PDF was saved and its file size.

## If the User Provides a URL

If the user runs `/geo-report-pdf https://example.com` with a URL:
1. First run a full audit: invoke the `geo-audit` skill for that URL
2. Then collect all the audit data from the generated report files
3. Generate the PDF as described above

## Parsing Markdown Audit Data

When extracting data from existing GEO markdown reports, look for these patterns:

- **GEO Score**: "GEO Score: XX/100" or "Overall: XX/100" or "GEO Readiness Score: XX"
- **Category Scores**: Score tables with columns like "Component | Score | Weight"
- **Platform Scores**: Tables with "Google AI Overviews", "ChatGPT", "Perplexity", etc.
- **Crawler Status**: Tables with "Allowed" or "Blocked" for GPTBot, ClaudeBot, etc.
- **Findings**: Sections titled "Key Findings", "Critical Issues", "Recommendations"
- **Action Items**: Sections titled "Quick Wins", "Action Plan", "Recommendations"

## Design Specifications

- **Page size**: US Letter (8.5" x 11")
- **Color palette**:
  - Navy primary: `#1a1a2e`
  - Blue accent: `#0f3460`
  - Coral highlight: `#e94560`
  - Green success: `#00b894`
  - Warning amber: `#fdcb6e`
  - Danger red: `#d63031`
  - Info blue: `#0984e3`
- **Score gauge colors**: green (80+), blue (60-79), yellow (40-59), red (below 40)
- **Every page**: Header line, page numbers, "Confidential" watermark, generation date
- **Fonts**: Helvetica family only (built into ReportLab, no external fonts needed)

## Command-Line PDF Tools (Fallback)

If Python is unavailable, these CLI tools can help with PDF operations:

```bash
# Extract text from PDF
pdftotext input.pdf output.txt
pdftotext -layout input.pdf output.txt  # Preserve layout

# Merge PDFs
qpdf --empty --pages file1.pdf file2.pdf -- merged.pdf

# Split pages
qpdf input.pdf --pages . 1-5 -- pages1-5.pdf

# Password protect
qpdf --encrypt userpass ownerpass 256 -- input.pdf encrypted.pdf
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: reportlab` | Run `pip install reportlab` |
| Unicode characters render as black boxes | Use `<sub>` and `<super>` tags instead of Unicode subscripts/superscripts |
| Font not found errors | Stick to built-in fonts: Helvetica, Helvetica-Bold, Courier, Times-Roman |
| PDF too large | Reduce Drawing resolution, compress images before embedding |
| Tables overflow page | Reduce colWidths or split across pages with `KeepTogether` |
| Script not found | Generate PDF inline using the ReportLab patterns in this document |

## Quick Reference

| Task | Best Tool | Notes |
|------|-----------|-------|
| Create GEO report PDF | reportlab (Platypus) | Use `scripts/generate_pdf_report.py` or inline code |
| Read existing PDFs | pypdf | `PdfReader("doc.pdf")` |
| Extract tables from PDF | pdfplumber | `page.extract_tables()` |
| Merge PDFs | pypdf | `PdfWriter.add_page()` |
| CLI text extraction | pdftotext | Part of poppler-utils |
| CLI merge/split | qpdf | `qpdf --empty --pages ...` |
