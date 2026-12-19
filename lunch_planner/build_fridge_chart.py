"""Build a printable, hand-fill weekly lunch chart for the fridge (A4 portrait PDF).

Usage: python3 build_fridge_chart.py [output.pdf]
"""
import os
import sys

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

PAGE_W, PAGE_H = A4
M = 24  # page margin

TITLE_BG = HexColor("#4A9BD1")
HEADER_BG = HexColor("#2E78B0")
DARK = HexColor("#1F3F5C")
LINE = HexColor("#8DB7D6")

# One color throughout: light-blue labels, rows alternating two tints of the same blue
DAY_COLOR = "#4A9BD1"
ROW_TINTS = ("#DCEEFA", "#EEF7FD")
# (short, full, label color, row tint)
DAYS = [
    (short, full, DAY_COLOR, ROW_TINTS[i % 2])
    for i, (short, full) in enumerate([
        ("MON", "Monday"), ("TUE", "Tuesday"), ("WED", "Wednesday"), ("THU", "Thursday"),
        ("FRI", "Friday"), ("SAT", "Saturday"), ("SUN", "Sunday"),
    ])
]

# column titles and widths (sum = page width - 2 margins)
COLS = [
    ("DAY", 74),
    ("MAIN DISH (with rice / roti)", 142),
    ("SIDE DISH 1", 104),
    ("SIDE DISH 2", 104),
    ("EXTRAS / REMINDER", 88),
    ("DONE", 35),
]
ROW_H = 80
HEAD_H = 22


def writing_lines(c, x, y, w, h, n=3):
    """Dotted lines to write on inside a cell whose bottom-left is (x, y)."""
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.setDash(1.2, 2.2)
    step = h / (n + 1)
    for k in range(1, n + 1):
        yy = y + step * k - 4
        c.line(x + 7, yy, x + w - 7, yy)
    c.setDash()


def build(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle("Weekly Lunch Plan")
    width = PAGE_W - 2 * M
    top = PAGE_H - M

    # Title band
    band_h = 52
    c.setFillColor(TITLE_BG)
    c.roundRect(M, top - band_h, width, band_h, 10, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 26)
    c.drawCentredString(PAGE_W / 2, top - 34, "WEEKLY LUNCH PLAN")

    # Week-of line + tagline
    y = top - band_h - 24
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(M + 2, y, "Week of:")
    c.setStrokeColor(DARK)
    c.setLineWidth(0.8)
    c.line(M + 60, y - 2, M + 200, y - 2)
    c.setFont("Helvetica-Oblique", 10)
    c.drawRightString(M + width - 2, y, "Got a lunch idea? Write it under the day you'll cook it!")

    # Column headers
    y -= 14
    head_top = y
    c.setFillColor(HEADER_BG)
    c.rect(M, head_top - HEAD_H, width, HEAD_H, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 8.5)
    x = M
    for title, w in COLS:
        c.drawCentredString(x + w / 2, head_top - HEAD_H + 7.5, title)
        x += w
    y = head_top - HEAD_H

    # Day rows
    for short, full, strong, light in DAYS:
        row_y = y - ROW_H
        x = M
        # day label block
        c.setFillColor(HexColor(strong))
        c.rect(x, row_y, COLS[0][1], ROW_H, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 22)
        c.drawCentredString(x + COLS[0][1] / 2, row_y + ROW_H / 2 + 4, short)
        c.setFont("Helvetica", 8.5)
        c.drawCentredString(x + COLS[0][1] / 2, row_y + ROW_H / 2 - 12, full)
        c.setFont("Helvetica", 8)
        c.drawCentredString(x + COLS[0][1] / 2, row_y + 9, "date: ____ / ____")
        x += COLS[0][1]
        # write-in cells
        for i, (_, w) in enumerate(COLS[1:], start=1):
            c.setFillColor(HexColor(light))
            c.rect(x, row_y, w, ROW_H, stroke=0, fill=1)
            if i < len(COLS) - 1:
                writing_lines(c, x, row_y, w, ROW_H)
            else:  # DONE tick box
                s = 20
                c.setFillColor(white)
                c.setStrokeColor(HexColor(strong))
                c.setLineWidth(1.6)
                c.roundRect(x + (w - s) / 2, row_y + (ROW_H - s) / 2, s, s, 3, stroke=1, fill=1)
            x += w
        # cell borders
        c.setStrokeColor(LINE)
        c.setLineWidth(0.8)
        x = M
        for _, w in COLS:
            c.rect(x, row_y, w, ROW_H, stroke=1, fill=0)
            x += w
        y = row_y

    # Outer border of the table
    c.setStrokeColor(DARK)
    c.setLineWidth(1.5)
    c.rect(M, y, width, head_top - y, stroke=1, fill=0)

    # Shopping list box
    y -= 12
    box_h = y - M
    c.setFillColor(HexColor(ROW_TINTS[1]))
    c.setStrokeColor(DARK)
    c.setLineWidth(1.2)
    c.roundRect(M, M, width, box_h, 8, stroke=1, fill=1)
    c.setFillColor(HEADER_BG)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(M + 12, y - 18, "SHOPPING LIST / NEXT WEEK'S IDEAS")
    # two columns of dotted lines
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.setDash(1.2, 2.2)
    half = width / 2
    ly = y - 38
    while ly > M + 8:
        c.line(M + 12, ly, M + half - 12, ly)
        c.line(M + half + 12, ly, M + width - 12, ly)
        ly -= 20
    c.setDash()

    c.showPage()
    c.save()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "Weekly_Lunch_Fridge_Chart.pdf")
    build(out)
    print(out)
