"""Build a colorful weekly lunch idea planner (Excel).

Usage: python3 build_lunch_planner.py [output.xlsx]
"""
import datetime as dt
import os
import sys

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

FONT = "Arial"
DARK = "4A2511"
TITLE_FILL = "C0583A"
HEADER_FILL = "8E3F1F"
INPUT_FILL = "FFF2B3"
WHITE = "FFFFFF"

# (day, strong color for the day label, light tint for the row)
DAYS = [
    ("MONDAY", "E57373", "FDE3E3"),
    ("TUESDAY", "F5A04A", "FEEBD7"),
    ("WEDNESDAY", "D4A017", "FDF6D3"),
    ("THURSDAY", "7CB86A", "E6F3E1"),
    ("FRIDAY", "4DB6AC", "DDF2EF"),
    ("SATURDAY", "6A9FE0", "E1ECFA"),
    ("SUNDAY", "A57CD6", "EEE4F8"),
]

HEADERS = [
    ("Day", 15),
    ("Date", 14),
    ("Main Dish\n(with rice / roti)", 30),
    ("Side Dish 1", 24),
    ("Side Dish 2", 24),
    ("Extras\n(curd, papad, pickle…)", 22),
    ("Prep Reminder\n(what to do the day before)", 30),
    ("Done?", 12),
]

MAINS = [
    "Rasam with white rice", "Sambar with white rice", "Kara kuzhambu with rice",
    "Mor kuzhambu with rice", "Vathal kuzhambu with rice", "Paruppu (dal) with rice",
    "Keerai kuzhambu with rice", "Poricha kuzhambu with rice", "Vegetable biryani",
    "Lemon rice", "Tamarind (puli) rice", "Tomato rice", "Coconut rice", "Curd rice",
    "Bisi bele bath", "Pulao", "Chapati with kurma", "Dal tadka with jeera rice",
    "Rajma chawal", "Chole with rice",
]
SIDES = [
    "Potato fry", "Potato poriyal", "Keerai poriyal", "Keerai kootu", "Beans poriyal",
    "Cabbage poriyal", "Carrot poriyal", "Beetroot poriyal", "Avial", "Vazhakkai fry",
    "Brinjal (kathirikai) fry", "Ladies finger (vendakkai) fry", "Chow chow kootu",
    "Pumpkin kootu", "Kothavarangai poriyal", "Cauliflower fry", "Mixed veg kootu",
    "Pavakkai fry", "Senai kizhangu fry", "Egg fry", "Omelette", "Chicken fry",
]
EXTRAS = [
    "Curd", "Appalam / papad", "Pickle", "Buttermilk", "Vadam", "Raita",
    "Salad", "Payasam", "Banana", "Mango pickle", "Onion pachadi",
]
LIST_ROWS = 60  # each idea-bank column has room for new ideas up to this row

thin = Side(style="thin", color="B58A73")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)


def fill(hex_color):
    return PatternFill("solid", start_color=hex_color, end_color=hex_color)


def build_idea_bank(wb):
    ws = wb.create_sheet("Idea Bank")
    ws.sheet_view.showGridLines = False
    ws["A1"] = "LUNCH IDEA BANK — add your own ideas at the bottom of any list; they appear in the planner dropdowns"
    ws["A1"].font = Font(name=FONT, bold=True, size=12, color=WHITE)
    ws["A1"].fill = fill(TITLE_FILL)
    ws.merge_cells("A1:C1")
    ws.row_dimensions[1].height = 26
    ws["A1"].alignment = Alignment(vertical="center", indent=1)

    cols = [("Main Dishes", MAINS, "E57373"), ("Side Dishes", SIDES, "7CB86A"),
            ("Extras", EXTRAS, "6A9FE0")]
    for c, (title, items, color) in enumerate(cols, start=1):
        letter = "ABC"[c - 1]
        ws.column_dimensions[letter].width = 32
        h = ws.cell(row=2, column=c, value=title)
        h.font = Font(name=FONT, bold=True, color=WHITE)
        h.fill = fill(color)
        h.alignment = Alignment(horizontal="center", vertical="center")
        h.border = BOX
        for r in range(3, LIST_ROWS + 1):
            cell = ws.cell(row=r, column=c)
            idx = r - 3
            if idx < len(items):
                cell.value = items[idx]
            cell.font = Font(name=FONT, color=DARK)
            cell.border = BOX
            if idx >= len(items):
                cell.fill = fill(INPUT_FILL)
    ws.row_dimensions[2].height = 22
    ws.freeze_panes = "A3"


def build_planner(wb):
    ws = wb.active
    ws.title = "Weekly Lunch Plan"
    ws.sheet_view.showGridLines = False
    last_col = "H"

    # Title + subtitle
    ws["A1"] = "🍛  WEEKLY LUNCH PLANNER"
    ws["A1"].font = Font(name=FONT, bold=True, size=20, color=WHITE)
    ws["A1"].fill = fill(TITLE_FILL)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.merge_cells(f"A1:{last_col}1")
    ws.row_dimensions[1].height = 40

    ws["A2"] = ("Got a lunch idea? Write it under the day you want to cook it — "
                "type anything, or pick from the dropdown (ideas live on the 'Idea Bank' tab).")
    ws["A2"].font = Font(name=FONT, italic=True, size=10, color=DARK)
    ws["A2"].fill = fill("FBE3D3")
    ws["A2"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.merge_cells(f"A2:{last_col}2")
    ws.row_dimensions[2].height = 24

    # Week start + progress
    ws["A4"] = "Week starting (Monday):"
    ws["A4"].font = Font(name=FONT, bold=True, color=DARK)
    ws.merge_cells("A4:B4")
    today = dt.date.today()
    ws["C4"] = today - dt.timedelta(days=today.weekday())
    ws["C4"].number_format = "dd mmm yyyy"
    ws["C4"].font = Font(name=FONT, bold=True, size=11, color="1F3FBF")
    ws["C4"].fill = fill(INPUT_FILL)
    ws["C4"].border = BOX
    ws["C4"].alignment = Alignment(horizontal="center")
    ws["C4"].comment = Comment("Type the Monday of the week you are planning; dates below update automatically.", "Planner")

    ws["E4"] = "Days planned:"
    ws["E4"].font = Font(name=FONT, bold=True, color=DARK)
    ws["E4"].alignment = Alignment(horizontal="right")
    ws["F4"] = '=COUNTA(C7:C13)&" of 7"'
    ws["G4"] = "Days done:"
    ws["G4"].font = Font(name=FONT, bold=True, color=DARK)
    ws["G4"].alignment = Alignment(horizontal="right")
    ws["H4"] = '=COUNTIF(H7:H13,"✓ Done")&" of 7"'
    for ref in ("F4", "H4"):
        ws[ref].font = Font(name=FONT, bold=True, color=WHITE)
        ws[ref].fill = fill(HEADER_FILL)
        ws[ref].alignment = Alignment(horizontal="center")
    ws.row_dimensions[4].height = 20

    # Header row
    for c, (text, width) in enumerate(HEADERS, start=1):
        cell = ws.cell(row=6, column=c, value=text)
        cell.font = Font(name=FONT, bold=True, color=WHITE, size=10)
        cell.fill = fill(HEADER_FILL)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BOX
        ws.column_dimensions[cell.column_letter].width = width
    ws.row_dimensions[6].height = 34

    # Day rows
    for i, (day, strong, light) in enumerate(DAYS):
        r = 7 + i
        ws.row_dimensions[r].height = 46
        d = ws.cell(row=r, column=1, value=day)
        d.font = Font(name=FONT, bold=True, color=WHITE, size=11)
        d.fill = fill(strong)
        d.alignment = Alignment(horizontal="center", vertical="center")
        d.border = BOX
        date = ws.cell(row=r, column=2, value=f"=$C$4+{i}")
        date.number_format = "ddd dd mmm"
        date.font = Font(name=FONT, bold=True, color=DARK)
        date.fill = fill(light)
        date.alignment = Alignment(horizontal="center", vertical="center")
        date.border = BOX
        for c in range(3, 9):
            cell = ws.cell(row=r, column=c)
            cell.fill = fill(light)
            cell.border = BOX
            cell.font = Font(name=FONT, size=11, color=DARK, bold=(c == 3))
            cell.alignment = Alignment(horizontal="center" if c == 8 else "left",
                                       vertical="center", wrap_text=True, indent=0 if c == 8 else 1)

    # Example row (Monday) to show the expected format
    ws["C7"] = "Rasam with white rice"
    ws["D7"] = "Potato fry"
    ws["E7"] = "Keerai poriyal"
    ws["F7"] = "Curd, appalam"
    ws["G7"] = "Buy keerai on Sunday; soak tamarind"
    ws["C7"].comment = Comment("Example row — overwrite it with your own plan.", "Planner")

    # Dropdowns: suggestions from the Idea Bank, but free typing is allowed
    def dropdown(col, src):
        dv = DataValidation(type="list", formula1=f"='Idea Bank'!${src}$3:${src}${LIST_ROWS}",
                            allow_blank=True, showErrorMessage=False)
        dv.add(f"{col}7:{col}13")
        ws.add_data_validation(dv)

    dropdown("C", "A")
    dropdown("D", "B")
    dropdown("E", "B")
    dropdown("F", "C")
    done = DataValidation(type="list", formula1='"✓ Done,Skipped,Swapped"', allow_blank=True)
    done.add("H7:H13")
    ws.add_data_validation(done)

    # Row turns green when done, gray when skipped
    ws.conditional_formatting.add(
        "C7:H13", FormulaRule(formula=['$H7="✓ Done"'], fill=fill("BDE5B0"),
                              font=Font(name=FONT, color="1E5B1A", bold=True)))
    ws.conditional_formatting.add(
        "C7:H13", FormulaRule(formula=['$H7="Skipped"'], fill=fill("E0E0E0"),
                              font=Font(name=FONT, color="777777", strike=True)))

    # Weekly notes / shopping list
    ws["A15"] = "🛒  SHOPPING LIST / NOTES FOR THE WEEK"
    ws["A15"].font = Font(name=FONT, bold=True, color=WHITE, size=11)
    ws["A15"].fill = fill(HEADER_FILL)
    ws["A15"].alignment = Alignment(vertical="center", indent=1)
    ws.merge_cells(f"A15:{last_col}15")
    ws.row_dimensions[15].height = 22
    for r in range(16, 20):
        ws.merge_cells(f"A{r}:{last_col}{r}")
        cell = ws[f"A{r}"]
        cell.fill = fill(INPUT_FILL)
        cell.font = Font(name=FONT, color=DARK)
        cell.alignment = Alignment(vertical="center", indent=1)
        for c in range(1, 9):
            ws.cell(row=r, column=c).border = BOX
        ws.row_dimensions[r].height = 20

    # Legend
    legend = [
        "HOW TO USE",
        "• Yellow cell (C4): type the Monday of your week — the dates fill in automatically.",
        "• Colored day rows (columns C–G): write your lunch idea on the day you want it. "
        "Type freely or click the cell and use the dropdown arrow.",
        "• Done? (column H): pick ✓ Done (row turns green), Skipped (grayed out) or Swapped.",
        "• Add new dishes to the 'Idea Bank' tab (yellow cells) — they show up in the dropdowns.",
        "• Monday is filled in as an example; just overwrite it.",
    ]
    for k, text in enumerate(legend):
        r = 21 + k
        ws.merge_cells(f"A{r}:{last_col}{r}")
        cell = ws[f"A{r}"]
        cell.value = text
        cell.font = Font(name=FONT, bold=(k == 0), size=10 if k else 11,
                         color=TITLE_FILL if k == 0 else DARK)
        cell.alignment = Alignment(vertical="center", wrap_text=True)

    ws.freeze_panes = "C7"
    ws.print_area = f"A1:{last_col}26"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True


def build(path):
    wb = Workbook()
    build_planner(wb)
    build_idea_bank(wb)
    wb.save(path)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "Weekly_Lunch_Planner.xlsx")
    build(out)
    print(out)
