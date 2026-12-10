# Sales Analysis

This folder contains a small Python script for cleaning and summarizing sales
data from `messy_sales.csv`.

## What `analyze_sales.py` does

The script:

- Normalizes text fields, dates, quantities, and unit prices.
- Infers a missing product category when the other rows identify one
  unambiguous category for that product.
- Reports data-quality issues and excludes duplicate order IDs from its
  analysis.
- Writes the cleaned rows to `messy_sales_cleaned.csv`.
- Calculates revenue by region and product, total revenue, quantity sold, the
  highest-revenue region and product, and the number of rows included.
- Creates SVG charts for revenue by region, revenue by product, and daily
  revenue in `sales_charts/`.

Rows with unusable quantities or prices, or no region, are omitted from the
sales totals. Rows with an invalid date can still contribute to totals but are
not included in the daily trend chart.

## Run it

From this folder, run:

```bash
python analyze_sales.py
```

The script uses only the Python standard library. It reads `messy_sales.csv`
from this folder and overwrites `messy_sales_cleaned.csv` and the generated
SVG charts each time it runs.
