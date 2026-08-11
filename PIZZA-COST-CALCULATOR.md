# Pizza Cost Estimator (Excel)

Open **[Pizza-Cost-Calculator.xlsx](Pizza-Cost-Calculator.xlsx)** in Excel, Google Sheets, or LibreOffice.

## What it does

1. Set **how many pizzas** you want to make (change anytime).
2. Add each **ingredient** with:
   - how it was purchased (**Piece**, **Ounce**, or **Pound**)
   - **bulk quantity** bought
   - **bulk cost** paid
3. Enter how much of that ingredient you **use per pizza** for each size (7″, 10″, 12″, 14″, 16″, 18″).
4. The sheet calculates **cost per pizza by size** and **total batch cost**.

Yellow cells are inputs. Green/tan cells are formulas.

## Sheets

| Sheet | Purpose |
|-------|---------|
| **Calculator** | Main form — ingredients, usage, costs |
| **Instructions** | Step-by-step how to fill it in |
| **Size Comparison** | Side-by-side costs + chart |

## Rebuild (optional)

If you edit the generator script:

```bash
python3 scripts/build_pizza_calculator.py
```
