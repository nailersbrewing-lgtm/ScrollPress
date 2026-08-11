#!/usr/bin/env python3
"""Generate Pizza Cost Estimator Excel workbook with live formulas."""

from __future__ import annotations

import math
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "Pizza-Cost-Calculator.xlsx"

SIZES = [
    ("7 inch", 7),
    ("10 inch", 10),
    ("12 inch", 12),
    ("14 inch", 14),
    ("16 inch", 16),
    ("18 inch", 18),
]

# Ingredient data rows
FIRST_ING = 12
LAST_ING = 21
USAGE_START = 6  # column F
COST_START = USAGE_START + len(SIZES)  # column L

# Sample rows: name, unit, bulk qty, bulk cost, usage per size
SAMPLES = [
    ("Dough ball", "Piece", 50, 40.00, [1, 1, 1, 1, 1, 1]),
    ("Pizza sauce", "Ounce", 107, 12.50, [2, 3, 4, 5, 6, 7]),
    ("Mozzarella", "Pound", 5, 22.00, [0.20, 0.35, 0.50, 0.65, 0.80, 1.00]),
    ("Pepperoni", "Piece", 1000, 18.00, [12, 18, 24, 30, 36, 42]),
    ("Olive oil", "Ounce", 33.8, 8.00, [0.25, 0.35, 0.50, 0.60, 0.75, 0.90]),
]

thin = Side(style="thin", color="B86B4B")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

FILL_TITLE = PatternFill("solid", fgColor="8B2E1F")
FILL_HEADER = PatternFill("solid", fgColor="C4452D")
FILL_USAGE = PatternFill("solid", fgColor="A65D3A")
FILL_INPUT = PatternFill("solid", fgColor="FFF8F0")
FILL_CALC = PatternFill("solid", fgColor="F5EDE6")
FILL_TOTAL = PatternFill("solid", fgColor="2F5D3A")
FILL_TOTAL_LIGHT = PatternFill("solid", fgColor="E4F0E7")
FILL_BATCH = PatternFill("solid", fgColor="1F4E2E")
FILL_NOTE = PatternFill("solid", fgColor="FFF3E0")

FONT_TITLE = Font(name="Calibri", size=22, bold=True, color="FFFFFF")
FONT_SECTION = Font(name="Calibri", size=14, bold=True, color="8B2E1F")
FONT_HEADER = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
FONT_LABEL = Font(name="Calibri", size=11, bold=True, color="3D2B1F")
FONT_BODY = Font(name="Calibri", size=11, color="3D2B1F")
FONT_TOTAL = Font(name="Calibri", size=12, bold=True, color="FFFFFF")
FONT_HINT = Font(name="Calibri", size=10, italic=True, color="6B5344")
FONT_COUNT = Font(name="Calibri", size=14, bold=True, color="8B2E1F")

MONEY = '"$"#,##0.00'
QTY = "0.00"


def style_header(cell, fill=FILL_HEADER):
    cell.font = FONT_HEADER
    cell.fill = fill
    cell.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
    cell.border = BORDER


def build() -> Path:
    wb = Workbook()

    ws = wb.active
    ws.title = "Calculator"
    build_calculator(ws)

    ws_help = wb.create_sheet("Instructions")
    build_instructions(ws_help)

    total_row = LAST_ING + 1
    ws_cmp = wb.create_sheet("Size Comparison")
    build_comparison(ws_cmp, total_row)

    wb.save(OUT)
    return OUT


def build_instructions(ws) -> None:
    ws["A1"] = "Pizza Cost Estimator — How to Use"
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_TITLE
    ws["A1"].alignment = Alignment(vertical="center", indent=1)
    ws.merge_cells("A1:F1")
    ws.row_dimensions[1].height = 36

    lines = [
        (3, "1. Open the Calculator sheet", True),
        (4, "Enter how many pizzas you want to make in the yellow “Number of pizzas” box.", False),
        (6, "2. Add your ingredients (bulk purchases)", True),
        (7, "In each ingredient row, fill in:", False),
        (8, "   • Ingredient name (flour, sauce, cheese, pepperoni, boxes, etc.)", False),
        (9, "   • How purchased — choose Piece, Ounce, or Pound from the dropdown", False),
        (10, "   • Bulk qty bought — how much you bought (e.g. 5 pounds, 107 ounces, 50 pieces)", False),
        (11, "   • Bulk cost ($) — what you paid for that whole purchase", False),
        (12, "The sheet automatically calculates Cost per Unit = Bulk Cost ÷ Bulk Qty.", False),
        (14, "3. Enter how much of each ingredient you use PER PIZZA by size", True),
        (15, "Under each size column (7\", 10\", 12\", 14\", 16\", 18\"), enter the amount used", False),
        (16, "in the SAME unit you selected for that ingredient.", False),
        (17, "Example: mozzarella purchased by the Pound → enter 0.50 on a 12\" if you use half a pound.", False),
        (18, "Example: pepperoni purchased by the Piece → enter 24 if you use 24 slices on a 14\".", False),
        (20, "4. Read your costs", True),
        (21, "Green “Cost / size pizza” columns show what each ingredient costs on one pizza of that size.", False),
        (22, "The Summary section shows total cost for ONE pizza of each size and for your whole batch.", False),
        (24, "Tips", True),
        (25, "• Change the number of pizzas anytime — batch totals update automatically.", False),
        (26, "• Use blank ingredient rows for more items (or insert rows and copy the formulas down).", False),
        (27, "• Replace the sample ingredients with your real pack sizes and prices.", False),
        (28, "• Yellow cells are for typing. Tan/green cells are formulas — don’t overwrite them.", False),
        (30, "All costs use Excel formulas, so totals recalculate as soon as you change an input.", False),
    ]

    for row, text, is_section in lines:
        cell = ws.cell(row=row, column=1, value=text)
        cell.font = FONT_SECTION if is_section else (FONT_HINT if text.startswith("   •") or text.startswith("Example") or text.startswith("•") else FONT_BODY)
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)

    ws.column_dimensions["A"].width = 100


def build_calculator(ws) -> None:
    ws.merge_cells("A1:Q1")
    ws["A1"] = "PIZZA COST ESTIMATOR"
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_TITLE
    ws["A1"].alignment = Alignment(vertical="center", horizontal="left", indent=1)
    ws.row_dimensions[1].height = 40

    ws.merge_cells("A2:Q2")
    ws["A2"] = (
        "Enter bulk ingredient costs and how much you use per pizza by size. "
        "Costs calculate automatically."
    )
    ws["A2"].font = FONT_HINT
    ws["A2"].fill = FILL_NOTE
    ws.row_dimensions[2].height = 22

    ws["A4"] = "BATCH"
    ws["A4"].font = FONT_SECTION

    ws["A5"] = "Number of pizzas"
    ws["A5"].font = FONT_LABEL
    ws["B5"] = 10
    ws["B5"].fill = FILL_INPUT
    ws["B5"].border = BORDER
    ws["B5"].font = FONT_COUNT
    ws["B5"].alignment = Alignment(horizontal="center")
    ws["C5"] = "← change this anytime"
    ws["C5"].font = FONT_HINT

    ws["A6"] = "Yellow cells = type here. Other colored cells = formulas (auto-calculated)."
    ws["A6"].font = FONT_HINT
    ws.merge_cells("A6:G6")

    ws["A10"] = "INGREDIENTS — bulk purchase + usage per pizza"
    ws["A10"].font = FONT_SECTION
    ws.merge_cells("A10:Q10")

    headers = {
        1: "Ingredient",
        2: "How purchased\n(Piece / Ounce / Pound)",
        3: "Bulk qty\nbought",
        4: "Bulk cost\n($)",
        5: "Cost per\nunit (auto)",
    }
    for col, text in headers.items():
        cell = ws.cell(row=11, column=col, value=text)
        style_header(cell)

    for i, (label, _) in enumerate(SIZES):
        cell = ws.cell(row=11, column=USAGE_START + i, value=f"Use per\n{label}")
        style_header(cell, FILL_USAGE)
        cell = ws.cell(row=11, column=COST_START + i, value=f"Cost /\n{label} pizza")
        style_header(cell, FILL_TOTAL)

    ws.row_dimensions[11].height = 38

    unit_dv = DataValidation(
        type="list",
        formula1='"Piece,Ounce,Pound"',
        allow_blank=True,
        showDropDown=False,
    )
    unit_dv.error = "Choose Piece, Ounce, or Pound"
    unit_dv.errorTitle = "Purchase unit"
    unit_dv.prompt = "Piece, Ounce, or Pound"
    unit_dv.promptTitle = "How purchased"
    ws.add_data_validation(unit_dv)
    unit_dv.add(f"B{FIRST_ING}:B{LAST_ING}")

    for offset in range(LAST_ING - FIRST_ING + 1):
        row = FIRST_ING + offset
        sample = SAMPLES[offset] if offset < len(SAMPLES) else None

        name = ws.cell(row=row, column=1, value=sample[0] if sample else None)
        name.fill = FILL_INPUT
        name.border = BORDER
        name.font = FONT_BODY

        unit = ws.cell(row=row, column=2, value=sample[1] if sample else None)
        unit.fill = FILL_INPUT
        unit.border = BORDER
        unit.font = FONT_BODY
        unit.alignment = Alignment(horizontal="center")

        qty = ws.cell(row=row, column=3, value=sample[2] if sample else None)
        qty.fill = FILL_INPUT
        qty.border = BORDER
        qty.number_format = QTY
        qty.alignment = Alignment(horizontal="center")

        cost = ws.cell(row=row, column=4, value=sample[3] if sample else None)
        cost.fill = FILL_INPUT
        cost.border = BORDER
        cost.number_format = MONEY
        cost.alignment = Alignment(horizontal="center")

        per_unit = ws.cell(
            row=row,
            column=5,
            value=f'=IF(OR(C{row}="",C{row}=0),"",D{row}/C{row})',
        )
        per_unit.fill = FILL_CALC
        per_unit.border = BORDER
        per_unit.number_format = MONEY
        per_unit.alignment = Alignment(horizontal="center")

        for i in range(len(SIZES)):
            u_col = USAGE_START + i
            c_col = COST_START + i
            usage_val = sample[4][i] if sample else None

            usage = ws.cell(row=row, column=u_col, value=usage_val)
            usage.fill = FILL_INPUT
            usage.border = BORDER
            usage.number_format = QTY
            usage.alignment = Alignment(horizontal="center")

            u_letter = get_column_letter(u_col)
            cost_cell = ws.cell(
                row=row,
                column=c_col,
                value=f'=IF(OR(E{row}="",{u_letter}{row}=""),"",E{row}*{u_letter}{row})',
            )
            cost_cell.fill = FILL_TOTAL_LIGHT
            cost_cell.border = BORDER
            cost_cell.number_format = MONEY
            cost_cell.alignment = Alignment(horizontal="center")

    total_row = LAST_ING + 1
    batch_row = total_row + 1

    for col in range(1, COST_START + len(SIZES)):
        cell = ws.cell(row=total_row, column=col)
        cell.fill = FILL_TOTAL
        cell.border = BORDER
        cell = ws.cell(row=batch_row, column=col)
        cell.fill = FILL_BATCH
        cell.border = BORDER

    ws.cell(row=total_row, column=1, value="TOTAL COST PER PIZZA →").font = Font(
        name="Calibri", size=11, bold=True, color="FFFFFF"
    )
    ws.cell(
        row=batch_row,
        column=1,
        value="TOTAL FOR YOUR BATCH (pizzas × cost) →",
    ).font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    for i in range(len(SIZES)):
        letter = get_column_letter(COST_START + i)
        cell = ws.cell(row=total_row, column=COST_START + i, value=f"=SUM({letter}{FIRST_ING}:{letter}{LAST_ING})")
        cell.fill = FILL_TOTAL
        cell.font = FONT_TOTAL
        cell.border = BORDER
        cell.number_format = MONEY
        cell.alignment = Alignment(horizontal="center")

        cell = ws.cell(row=batch_row, column=COST_START + i, value=f"=$B$5*{letter}{total_row}")
        cell.fill = FILL_BATCH
        cell.font = FONT_TOTAL
        cell.border = BORDER
        cell.number_format = MONEY
        cell.alignment = Alignment(horizontal="center")

    ws.row_dimensions[total_row].height = 24
    ws.row_dimensions[batch_row].height = 24

    # Summary block
    sum_start = batch_row + 3
    ws.cell(row=sum_start, column=1, value="SUMMARY BY SIZE").font = FONT_SECTION

    for col, text in enumerate(
        ["Pizza size", "Cost for 1 pizza", "Cost for your batch", "Notes"], start=1
    ):
        cell = ws.cell(row=sum_start + 1, column=col, value=text)
        style_header(cell)

    for i, (label, _) in enumerate(SIZES):
        row = sum_start + 2 + i
        letter = get_column_letter(COST_START + i)

        size_cell = ws.cell(row=row, column=1, value=label)
        size_cell.border = BORDER
        size_cell.font = FONT_LABEL
        size_cell.fill = FILL_INPUT

        one = ws.cell(row=row, column=2, value=f"={letter}{total_row}")
        one.border = BORDER
        one.number_format = MONEY
        one.fill = FILL_TOTAL_LIGHT
        one.font = Font(name="Calibri", size=12, bold=True)

        batch = ws.cell(row=row, column=3, value=f"=$B$5*B{row}")
        batch.border = BORDER
        batch.number_format = MONEY
        batch.fill = FILL_CALC

        note = ws.cell(row=row, column=4, value="")
        note.border = BORDER
        note.fill = FILL_INPUT

    tip_row = sum_start + 2 + len(SIZES) + 1
    ws.cell(
        row=tip_row,
        column=1,
        value="Quick tip: Cost per pizza = (Bulk cost ÷ Bulk qty) × Amount used on that size.",
    ).font = FONT_HINT
    ws.merge_cells(start_row=tip_row, start_column=1, end_row=tip_row, end_column=6)
    ws.cell(
        row=tip_row + 1,
        column=1,
        value="Sample rows are starters — replace with your real ingredients, pack sizes, and prices.",
    ).font = FONT_HINT
    ws.merge_cells(start_row=tip_row + 1, start_column=1, end_row=tip_row + 1, end_column=6)

    widths = {"A": 22, "B": 16, "C": 12, "D": 12, "E": 12}
    for i in range(len(SIZES)):
        widths[get_column_letter(USAGE_START + i)] = 11
        widths[get_column_letter(COST_START + i)] = 12
    for col, width in widths.items():
        ws.column_dimensions[col].width = width

    ws.freeze_panes = "A12"
    ws.print_title_rows = "1:11"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


def build_comparison(ws, total_row: int) -> None:
    ws["A1"] = "COST BY PIZZA SIZE"
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_TITLE
    ws.merge_cells("A1:D1")
    ws.row_dimensions[1].height = 36
    ws["A1"].alignment = Alignment(vertical="center", indent=1)

    ws["A2"] = (
        "Linked to the Calculator sheet. Change ingredients or pizza count there — "
        "this updates automatically."
    )
    ws["A2"].font = FONT_HINT
    ws.merge_cells("A2:D2")

    ws["A4"] = "Number of pizzas in batch"
    ws["A4"].font = FONT_LABEL
    ws["B4"] = "=Calculator!B5"
    ws["B4"].fill = FILL_CALC
    ws["B4"].border = BORDER
    ws["B4"].font = FONT_COUNT

    for col, text in enumerate(
        ["Pizza size", "Cost per pizza", "Batch total", "Cost per square inch"], start=1
    ):
        cell = ws.cell(row=6, column=col, value=text)
        style_header(cell)

    for i, (label, inches) in enumerate(SIZES):
        row = 7 + i
        c_letter = get_column_letter(COST_START + i)
        area = math.pi * (inches / 2) ** 2

        size = ws.cell(row=row, column=1, value=label)
        size.border = BORDER
        size.font = FONT_BODY

        one = ws.cell(row=row, column=2, value=f"=Calculator!{c_letter}{total_row}")
        one.border = BORDER
        one.number_format = MONEY
        one.fill = FILL_TOTAL_LIGHT

        batch = ws.cell(row=row, column=3, value=f"=$B$4*B{row}")
        batch.border = BORDER
        batch.number_format = MONEY
        batch.fill = FILL_CALC

        per_sq = ws.cell(
            row=row,
            column=4,
            value=f'=IF(B{row}=0,"",B{row}/{area:.6f})',
        )
        per_sq.border = BORDER
        per_sq.number_format = '"$"#,##0.0000'
        per_sq.fill = FILL_INPUT

    chart = BarChart()
    chart.type = "col"
    chart.title = "Cost per pizza by size"
    chart.y_axis.title = "Dollars"
    data = Reference(ws, min_col=2, min_row=6, max_row=6 + len(SIZES), max_col=2)
    cats = Reference(ws, min_col=1, min_row=7, max_row=6 + len(SIZES))
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.shape = 4
    chart.width = 15
    chart.height = 8
    ws.add_chart(chart, "A15")

    ws["A14"] = "Cost per square inch helps compare value across sizes (optional)."
    ws["A14"].font = FONT_HINT
    ws.merge_cells("A14:D14")

    for col, width in zip("ABCD", [14, 16, 14, 20]):
        ws.column_dimensions[col].width = width


if __name__ == "__main__":
    path = build()
    print(f"Wrote {path}")
