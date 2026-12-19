"""Build a color-rich, high-contrast habit tracker page (warm copper/peach palette).

Usage: python3 build_tracker.py [output.pdf]
"""
import os
import sys

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# Palette: warm copper / peach, solid and saturated
HEADER_BAR = HexColor("#8E3F1F")
TITLE = HexColor("#5A2E1A")
MONTH_ROW = HexColor("#A94A24")
DAY_ROW = HexColor("#C8693F")
ROW_A = HexColor("#F6CDB3")
ROW_B = HexColor("#FBE3D3")
NAME_A = HexColor("#EBAE8C")
NAME_B = HexColor("#F2C4A8")
TOTAL_A = HexColor("#E0946C")
TOTAL_B = HexColor("#E8A985")
GRID = HexColor("#8B4A2B")
BORDER = HexColor("#5A2E1A")
QUOTE_BG = HexColor("#B9502F")
DARK_TEXT = HexColor("#3B1E10")

PAGE_W, PAGE_H = letter
MARGIN_X = 28
NAME_W = 100
TOTAL_W = 38
HEAD_H = 18
ROW_H = 17.5
N_ROWS = 15
QUOTE_H = 36
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
          "JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "ALL"]
QUOTES = [
    "\u201cPeople do not decide their futures, they decide their habits "
    "and their habits decide their futures.\u201d \u2014 F.M. Alexander",
    "\u201cNothing is stronger than habit.\u201d \u2014 Ovid",
]


def draw_block(c, top):
    """Draw one tracker block whose top edge is at y=top. Returns the bottom y."""
    x0 = MARGIN_X
    width = PAGE_W - 2 * MARGIN_X
    day_x0 = x0 + NAME_W
    day_w = (width - NAME_W - TOTAL_W) / 31
    total_x = day_x0 + 31 * day_w
    grid_top = top
    grid_bottom = top - 2 * HEAD_H - N_ROWS * ROW_H

    # MONTH row
    y = top - HEAD_H
    c.setFillColor(MONTH_ROW)
    c.rect(x0, y, width, HEAD_H, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(x0 + 8, y + 5.5, "MONTH")
    slot = (width - NAME_W) / len(MONTHS)
    for i, m in enumerate(MONTHS):
        c.drawCentredString(day_x0 + slot * (i + 0.5), y + 5.5, m)

    # HABIT / day-number row
    y -= HEAD_H
    c.setFillColor(DAY_ROW)
    c.rect(x0, y, width, HEAD_H, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(x0 + 8, y + 5.5, "HABIT")
    c.setFont("Helvetica-Bold", 6.5)
    for d in range(31):
        c.drawCentredString(day_x0 + day_w * (d + 0.5), y + 6, str(d + 1))
    c.setFont("Helvetica-Bold", 7)
    c.drawCentredString(total_x + TOTAL_W / 2, y + 6, "TOTAL")

    # Habit rows
    for r in range(N_ROWS):
        y -= ROW_H
        even = r % 2 == 0
        c.setFillColor(ROW_A if even else ROW_B)
        c.rect(day_x0, y, 31 * day_w, ROW_H, stroke=0, fill=1)
        c.setFillColor(NAME_A if even else NAME_B)
        c.rect(x0, y, NAME_W, ROW_H, stroke=0, fill=1)
        c.setFillColor(TOTAL_A if even else TOTAL_B)
        c.rect(total_x, y, TOTAL_W, ROW_H, stroke=0, fill=1)

    # Grid lines: crisp, solid
    c.setStrokeColor(GRID)
    c.setLineWidth(0.6)
    rows_top = top - 2 * HEAD_H
    for r in range(N_ROWS + 1):
        yy = rows_top - r * ROW_H
        c.line(x0, yy, x0 + width, yy)
    for d in range(32):
        xx = day_x0 + d * day_w
        c.line(xx, rows_top + HEAD_H, xx, grid_bottom)
    # Heavier separators around the name and total columns, and under the headers
    c.setLineWidth(1.1)
    c.line(day_x0, grid_top, day_x0, grid_bottom)
    c.line(total_x, rows_top + HEAD_H, total_x, grid_bottom)
    c.line(x0, rows_top, x0 + width, rows_top)
    c.setStrokeColor(white)
    c.setLineWidth(0.6)
    c.line(x0, top - HEAD_H, x0 + width, top - HEAD_H)

    # Outer border
    c.setStrokeColor(BORDER)
    c.setLineWidth(1.5)
    c.rect(x0, grid_bottom, width, grid_top - grid_bottom, stroke=1, fill=0)

    return grid_bottom


def draw_quote(c, top, text):
    x0 = MARGIN_X
    width = PAGE_W - 2 * MARGIN_X
    y = top - QUOTE_H
    c.setFillColor(QUOTE_BG)
    c.rect(x0, y, width, QUOTE_H, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Times-BoldItalic", 10.5)
    c.drawCentredString(x0 + width / 2, y + QUOTE_H / 2 - 4, text)
    return y


def build(path):
    c = canvas.Canvas(path, pagesize=letter)
    c.setTitle("Habit Tracker Template")

    # Header bar
    bar_h = 30
    c.setFillColor(HEADER_BAR)
    c.rect(0, PAGE_H - bar_h, PAGE_W, bar_h, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(MARGIN_X + 8, PAGE_H - bar_h + 11, "HABIT TRACKER")

    # Title
    c.setFillColor(TITLE)
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 62, "HABIT TRACKER TEMPLATE")

    top = PAGE_H - 82
    for i, quote in enumerate(QUOTES):
        bottom = draw_block(c, top)
        bottom = draw_quote(c, bottom, quote)
        top = bottom - 12

    c.showPage()
    c.save()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "Habit_Tracker_Color.pdf")
    build(out)
    print(out)
