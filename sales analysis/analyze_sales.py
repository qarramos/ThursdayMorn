import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape


BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "messy_sales.csv"
CLEANED_FILE = BASE_DIR / "messy_sales_cleaned.csv"
CHART_DIR = BASE_DIR / "sales_charts"

NUMBER_WORDS = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
}

FIELD_NAMES = [
    "Date",
    "Order_ID",
    "Region",
    "Salesperson",
    "Product",
    "Category",
    "Quantity",
    "Unit_Price",
]


def clean_text(value):
    return " ".join(value.strip().split())


def parse_date(value):
    value = clean_text(value)
    if not value:
        return "", "missing"

    for date_format in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, date_format).date().isoformat(), ""
        except ValueError:
            continue
    return value, "invalid date left unchanged"


def parse_quantity(value):
    value = clean_text(value).lower()
    if not value:
        return "", "missing"
    if value in NUMBER_WORDS:
        return str(NUMBER_WORDS[value]), "inferred number word"
    try:
        quantity = int(value)
        return str(quantity), ""
    except ValueError:
        return value, "invalid quantity left unchanged"


def parse_price(value):
    value = clean_text(value).replace("£", "").replace(",", "")
    if not value:
        return "", "missing"
    try:
        price = float(value)
        return f"{price:.2f}", ""
    except ValueError:
        return value, "invalid price left unchanged"


def read_and_clean_rows():
    with INPUT_FILE.open("r", encoding="utf-8-sig", newline="") as source:
        raw_rows = list(csv.DictReader(source))

    # Learn categories only from unambiguous, existing product/category pairs.
    product_categories = defaultdict(set)
    for row in raw_rows:
        product = clean_text(row["Product"]).title()
        category = clean_text(row["Category"]).lower()
        if product and category:
            product_categories[product].add(category)

    category_lookup = {
        product: next(iter(categories))
        for product, categories in product_categories.items()
        if len(categories) == 1
    }

    cleaned_rows = []
    issues = []
    seen_order_ids = set()

    for line_number, raw_row in enumerate(raw_rows, start=2):
        row = {field: clean_text(raw_row.get(field, "")) for field in FIELD_NAMES}

        row["Date"], date_issue = parse_date(row["Date"])
        row["Region"] = row["Region"].title()
        row["Salesperson"] = clean_text(row["Salesperson"])
        row["Product"] = clean_text(row["Product"]).title()
        row["Category"] = clean_text(row["Category"]).lower()

        row["Quantity"], quantity_issue = parse_quantity(row["Quantity"])
        row["Unit_Price"], price_issue = parse_price(row["Unit_Price"])

        if not row["Category"]:
            inferred_category = category_lookup.get(row["Product"])
            if inferred_category:
                row["Category"] = inferred_category
                issues.append((line_number, "Category", "inferred from product"))

        for field, issue in (
            ("Date", date_issue),
            ("Quantity", quantity_issue),
            ("Unit_Price", price_issue),
        ):
            if issue:
                issues.append((line_number, field, issue))

        order_id = row["Order_ID"]
        if not order_id:
            issues.append((line_number, "Order_ID", "missing"))
        elif order_id in seen_order_ids:
            issues.append((line_number, "Order_ID", "duplicate row excluded"))
            continue
        else:
            seen_order_ids.add(order_id)

        for field in ("Region", "Salesperson", "Product"):
            if not row[field]:
                issues.append((line_number, field, "missing"))

        cleaned_rows.append(row)

    return cleaned_rows, issues


def get_valid_sales(rows):
    sales = []
    for row in rows:
        try:
            quantity = int(row["Quantity"])
            unit_price = float(row["Unit_Price"])
        except (TypeError, ValueError):
            continue

        if not row["Region"]:
            continue

        sales.append(
            {
                "date": row["Date"],
                "region": row["Region"],
                "product": row["Product"],
                "quantity": quantity,
                "revenue": quantity * unit_price,
            }
        )

    return sales


def write_bar_chart(filename, title, values, value_format):
    width = 900
    left = 220
    right = 95
    top = 80
    row_height = 46
    height = top + max(len(values), 1) * row_height + 55
    plot_width = width - left - right
    maximum = max(values.values(), default=0) or 1

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<style>text{font-family:Arial,sans-serif;fill:#253247}.title{font-size:22px;font-weight:bold}.label{font-size:14px}.value{font-size:13px}.grid{stroke:#dbe2ea;stroke-width:1}.bar{fill:#3274a1}</style>",
        f'<text class="title" x="{left}" y="38">{escape(title)}</text>',
    ]

    if not values:
        svg.append(f'<text class="label" x="{left}" y="{top}">No usable data</text>')
    else:
        for tick in range(5):
            x = left + plot_width * tick / 4
            tick_value = maximum * tick / 4
            svg.append(
                f'<line class="grid" x1="{x:.1f}" y1="{top - 12}" x2="{x:.1f}" y2="{height - 35}"/>'
            )
            svg.append(
                f'<text class="value" text-anchor="middle" x="{x:.1f}" y="{height - 14}">{escape(value_format(tick_value))}</text>'
            )

        for index, (label, value) in enumerate(
            sorted(values.items(), key=lambda item: item[1], reverse=True)
        ):
            y = top + index * row_height
            bar_width = max(0, plot_width * value / maximum)
            svg.append(
                f'<text class="label" text-anchor="end" x="{left - 12}" y="{y + 19}">{escape(label)}</text>'
            )
            svg.append(
                f'<rect class="bar" x="{left}" y="{y}" width="{bar_width:.1f}" height="25" rx="3"/>'
            )
            svg.append(
                f'<text class="value" x="{left + bar_width + 7:.1f}" y="{y + 18}">{escape(value_format(value))}</text>'
            )

    svg.append("</svg>")
    (CHART_DIR / filename).write_text("\n".join(svg), encoding="utf-8")


def write_daily_trend_chart(daily_revenue):
    width = 900
    height = 430
    left = 75
    right = 35
    top = 75
    bottom = 75
    plot_width = width - left - right
    plot_height = height - top - bottom
    days = sorted(daily_revenue)
    maximum = max(daily_revenue.values(), default=0) or 1

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<style>text{font-family:Arial,sans-serif;fill:#253247}.title{font-size:22px;font-weight:bold}.label{font-size:12px}.grid{stroke:#dbe2ea;stroke-width:1}.line{fill:none;stroke:#3274a1;stroke-width:3}.point{fill:#3274a1}</style>",
        f'<text class="title" x="{left}" y="38">Daily sales revenue</text>',
    ]

    if not days:
        svg.append(f'<text class="label" x="{left}" y="{top}">No usable dated sales</text>')
    else:
        points = []
        for tick in range(5):
            y = top + plot_height * (1 - tick / 4)
            tick_value = maximum * tick / 4
            svg.append(
                f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}"/>'
            )
            svg.append(
                f'<text class="label" text-anchor="end" x="{left - 8}" y="{y + 4:.1f}">GBP {tick_value:,.0f}</text>'
            )

        for index, day in enumerate(days):
            x = left + (plot_width / (len(days) - 1) * index if len(days) > 1 else plot_width / 2)
            y = top + plot_height * (1 - daily_revenue[day] / maximum)
            points.append(f"{x:.1f},{y:.1f}")
            svg.append(
                f'<circle class="point" cx="{x:.1f}" cy="{y:.1f}" r="4"><title>{escape(day)}: GBP {daily_revenue[day]:,.2f}</title></circle>'
            )
            svg.append(
                f'<text class="label" text-anchor="middle" x="{x:.1f}" y="{height - 35}">{escape(day[5:])}</text>'
            )

        if len(points) > 1:
            svg.append(f'<polyline class="line" points="{" ".join(points)}"/>')
            # Place the line over gridlines and under the point markers.
            point_elements = [item for item in svg if item.startswith('<circle class="point"')]
            svg = [item for item in svg if not item.startswith('<circle class="point"')]
            svg.extend(point_elements)

    svg.append("</svg>")
    (CHART_DIR / "daily_sales_trend.svg").write_text("\n".join(svg), encoding="utf-8")


def write_cleaned_csv(rows):
    try:
        with CLEANED_FILE.open("w", encoding="utf-8-sig", newline="") as destination:
            writer = csv.DictWriter(destination, fieldnames=FIELD_NAMES)
            writer.writeheader()
            writer.writerows(rows)
    except PermissionError as error:
        raise PermissionError(
            f"Cannot write {CLEANED_FILE}. Close it if it is open in another "
            "app (such as Excel), and check that you have write access to this folder."
        ) from error


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Could not find {INPUT_FILE}")

    rows, issues = read_and_clean_rows()
    write_cleaned_csv(rows)
    sales = get_valid_sales(rows)
    region_revenue = defaultdict(float)
    product_revenue = defaultdict(float)
    daily_revenue = defaultdict(float)
    quantity_sold = 0

    for sale in sales:
        region_revenue[sale["region"]] += sale["revenue"]
        if sale["product"]:
            product_revenue[sale["product"]] += sale["revenue"]
        quantity_sold += sale["quantity"]
        if sale["date"]:
            try:
                datetime.strptime(sale["date"], "%Y-%m-%d")
            except ValueError:
                continue
            daily_revenue[sale["date"]] += sale["revenue"]

    total_revenue = sum(region_revenue.values())
    top_region = max(region_revenue, key=region_revenue.get) if region_revenue else "N/A"
    top_product = max(product_revenue, key=product_revenue.get) if product_revenue else "N/A"

    print("Sales totals by region:")
    for region in sorted(region_revenue):
        print(f"{region}: GBP {region_revenue[region]:,.2f}")

    print("\nAdditional summary:")
    print(f"Total revenue: GBP {total_revenue:,.2f}")
    print(f"Quantity sold: {quantity_sold}")
    print(f"Top region: {top_region}")
    print(f"Top product by revenue: {top_product}")
    print(f"Rows included in totals: {len(sales)}")
    print(f"Cleaned file: {CLEANED_FILE.name}")

    CHART_DIR.mkdir(exist_ok=True)
    write_bar_chart(
        "sales_by_region.svg",
        "Revenue by region",
        region_revenue,
        lambda value: f"GBP {value:,.0f}",
    )
    write_bar_chart(
        "sales_by_product.svg",
        "Revenue by product",
        product_revenue,
        lambda value: f"GBP {value:,.0f}",
    )
    write_daily_trend_chart(daily_revenue)
    print(f"Charts saved in: {CHART_DIR.name}")

    print("\nCleaning notes:")

    if not issues:
        print("No data issues found.")
    else:
        for line_number, field, issue in issues:
            print(f"Line {line_number} - {field}: {issue}")


if __name__ == "__main__":
    main()
