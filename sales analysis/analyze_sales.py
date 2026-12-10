import csv
from collections import defaultdict
from datetime import datetime
from xml.sax.saxutils import escape

import config


def clean_text(value):
    return " ".join(value.strip().split())


def parse_date(value):
    value = clean_text(value)
    if not value:
        return "", config.ISSUE_MISSING

    for date_format in config.DATE_FORMATS:
        try:
            parsed_date = datetime.strptime(value, date_format).date()
            return parsed_date.strftime(config.OUTPUT_DATE_FORMAT), ""
        except ValueError:
            continue
    return value, config.ISSUE_INVALID_DATE


def parse_quantity(value):
    value = clean_text(value).lower()
    if not value:
        return "", config.ISSUE_MISSING
    if value in config.NUMBER_WORDS:
        return str(config.NUMBER_WORDS[value]), config.ISSUE_INFERRED_NUMBER_WORD
    try:
        quantity = int(value)
        return str(quantity), ""
    except ValueError:
        return value, config.ISSUE_INVALID_QUANTITY


def parse_price(value):
    value = (
        clean_text(value)
        .replace(config.CURRENCY_SYMBOL, "")
        .replace(config.PRICE_THOUSANDS_SEPARATOR, "")
    )
    if not value:
        return "", config.ISSUE_MISSING
    try:
        price = float(value)
        return f"{price:.{config.PRICE_DECIMAL_PLACES}f}", ""
    except ValueError:
        return value, config.ISSUE_INVALID_PRICE


def read_and_clean_rows():
    with config.INPUT_FILE.open(
        "r", encoding=config.CSV_INPUT_ENCODING, newline=config.CSV_NEWLINE
    ) as source:
        raw_rows = list(csv.DictReader(source, delimiter=config.CSV_DELIMITER))

    # Learn categories only from unambiguous, existing product/category pairs.
    product_categories = defaultdict(set)
    for row in raw_rows:
        product = clean_text(row[config.PRODUCT_FIELD]).title()
        category = clean_text(row[config.CATEGORY_FIELD]).lower()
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

    for line_number, raw_row in enumerate(
        raw_rows, start=config.FIRST_DATA_LINE_NUMBER
    ):
        row = {
            field: clean_text(raw_row.get(field, ""))
            for field in config.FIELD_NAMES
        }

        row[config.DATE_FIELD], date_issue = parse_date(row[config.DATE_FIELD])
        row[config.REGION_FIELD] = row[config.REGION_FIELD].title()
        row[config.SALESPERSON_FIELD] = clean_text(row[config.SALESPERSON_FIELD])
        row[config.PRODUCT_FIELD] = clean_text(row[config.PRODUCT_FIELD]).title()
        row[config.CATEGORY_FIELD] = clean_text(row[config.CATEGORY_FIELD]).lower()

        row[config.QUANTITY_FIELD], quantity_issue = parse_quantity(
            row[config.QUANTITY_FIELD]
        )
        row[config.UNIT_PRICE_FIELD], price_issue = parse_price(
            row[config.UNIT_PRICE_FIELD]
        )

        if not row[config.CATEGORY_FIELD]:
            inferred_category = category_lookup.get(row[config.PRODUCT_FIELD])
            if inferred_category:
                row[config.CATEGORY_FIELD] = inferred_category
                issues.append(
                    (line_number, config.CATEGORY_FIELD, config.ISSUE_INFERRED_CATEGORY)
                )

        for field, issue in (
            (config.DATE_FIELD, date_issue),
            (config.QUANTITY_FIELD, quantity_issue),
            (config.UNIT_PRICE_FIELD, price_issue),
        ):
            if issue:
                issues.append((line_number, field, issue))

        order_id = row[config.ORDER_ID_FIELD]
        if not order_id:
            issues.append(
                (line_number, config.ORDER_ID_FIELD, config.ISSUE_MISSING)
            )
        elif order_id in seen_order_ids:
            issues.append(
                (line_number, config.ORDER_ID_FIELD, config.ISSUE_DUPLICATE_ORDER_ID)
            )
            continue
        else:
            seen_order_ids.add(order_id)

        for field in (
            config.REGION_FIELD,
            config.SALESPERSON_FIELD,
            config.PRODUCT_FIELD,
        ):
            if not row[field]:
                issues.append((line_number, field, config.ISSUE_MISSING))

        cleaned_rows.append(row)

    return cleaned_rows, issues


def get_valid_sales(rows):
    sales = []
    for row in rows:
        try:
            quantity = int(row[config.QUANTITY_FIELD])
            unit_price = float(row[config.UNIT_PRICE_FIELD])
        except (TypeError, ValueError):
            continue

        if not row[config.REGION_FIELD]:
            continue

        sales.append(
            {
                "date": row[config.DATE_FIELD],
                "region": row[config.REGION_FIELD],
                "product": row[config.PRODUCT_FIELD],
                "quantity": quantity,
                "revenue": quantity * unit_price,
            }
        )

    return sales


def write_bar_chart(filename, title, values, value_format):
    height = (
        config.BAR_CHART_TOP
        + max(len(values), 1) * config.BAR_CHART_ROW_HEIGHT
        + config.BAR_CHART_BOTTOM
    )
    plot_width = config.BAR_CHART_WIDTH - config.BAR_CHART_LEFT - config.BAR_CHART_RIGHT
    maximum = max(values.values(), default=0) or 1

    svg = [
        f'<svg xmlns="{config.SVG_NAMESPACE}" width="{config.BAR_CHART_WIDTH}" height="{height}" viewBox="0 0 {config.BAR_CHART_WIDTH} {height}">',
        f"<style>{config.BAR_CHART_CSS}</style>",
        f'<text class="title" x="{config.BAR_CHART_LEFT}" y="{config.BAR_CHART_TITLE_Y}">{escape(title)}</text>',
    ]

    if not values:
        svg.append(
            f'<text class="label" x="{config.BAR_CHART_LEFT}" y="{config.BAR_CHART_TOP}">{config.BAR_CHART_NO_DATA_LABEL}</text>'
        )
    else:
        for tick in range(config.CHART_TICK_COUNT):
            tick_fraction = tick / (config.CHART_TICK_COUNT - 1)
            x = config.BAR_CHART_LEFT + plot_width * tick_fraction
            tick_value = maximum * tick_fraction
            svg.append(
                f'<line class="grid" x1="{x:.1f}" y1="{config.BAR_CHART_TOP - config.BAR_CHART_GRID_TOP_OFFSET}" x2="{x:.1f}" y2="{height - config.BAR_CHART_GRID_BOTTOM_OFFSET}"/>'
            )
            svg.append(
                f'<text class="value" text-anchor="middle" x="{x:.1f}" y="{height - config.BAR_CHART_TICK_LABEL_BOTTOM_OFFSET}">{escape(value_format(tick_value))}</text>'
            )

        for index, (label, value) in enumerate(
            sorted(values.items(), key=lambda item: item[1], reverse=True)
        ):
            y = config.BAR_CHART_TOP + index * config.BAR_CHART_ROW_HEIGHT
            bar_width = max(0, plot_width * value / maximum)
            svg.append(
                f'<text class="label" text-anchor="end" x="{config.BAR_CHART_LEFT - config.BAR_CHART_LABEL_LEFT_OFFSET}" y="{y + config.BAR_CHART_LABEL_TOP_OFFSET}">{escape(label)}</text>'
            )
            svg.append(
                f'<rect class="bar" x="{config.BAR_CHART_LEFT}" y="{y}" width="{bar_width:.1f}" height="{config.BAR_CHART_BAR_HEIGHT}" rx="{config.BAR_CHART_BAR_RADIUS}"/>'
            )
            svg.append(
                f'<text class="value" x="{config.BAR_CHART_LEFT + bar_width + config.BAR_CHART_VALUE_LEFT_OFFSET:.1f}" y="{y + config.BAR_CHART_VALUE_TOP_OFFSET}">{escape(value_format(value))}</text>'
            )

    svg.append("</svg>")
    (config.CHART_DIR / filename).write_text(
        "\n".join(svg), encoding=config.SVG_ENCODING
    )


def write_daily_trend_chart(daily_revenue):
    plot_width = (
        config.DAILY_CHART_WIDTH
        - config.DAILY_CHART_LEFT
        - config.DAILY_CHART_RIGHT
    )
    plot_height = (
        config.DAILY_CHART_HEIGHT
        - config.DAILY_CHART_TOP
        - config.DAILY_CHART_BOTTOM
    )
    days = sorted(daily_revenue)
    maximum = max(daily_revenue.values(), default=0) or 1

    svg = [
        f'<svg xmlns="{config.SVG_NAMESPACE}" width="{config.DAILY_CHART_WIDTH}" height="{config.DAILY_CHART_HEIGHT}" viewBox="0 0 {config.DAILY_CHART_WIDTH} {config.DAILY_CHART_HEIGHT}">',
        f"<style>{config.DAILY_CHART_CSS}</style>",
        f'<text class="title" x="{config.DAILY_CHART_LEFT}" y="{config.DAILY_CHART_TITLE_Y}">{config.DAILY_CHART_TITLE}</text>',
    ]

    if not days:
        svg.append(
            f'<text class="label" x="{config.DAILY_CHART_LEFT}" y="{config.DAILY_CHART_TOP}">{config.DAILY_CHART_NO_DATA_LABEL}</text>'
        )
    else:
        points = []
        for tick in range(config.CHART_TICK_COUNT):
            tick_fraction = tick / (config.CHART_TICK_COUNT - 1)
            y = config.DAILY_CHART_TOP + plot_height * (1 - tick_fraction)
            tick_value = maximum * tick_fraction
            svg.append(
                f'<line class="grid" x1="{config.DAILY_CHART_LEFT}" y1="{y:.1f}" x2="{config.DAILY_CHART_WIDTH - config.DAILY_CHART_RIGHT}" y2="{y:.1f}"/>'
            )
            svg.append(
                f'<text class="label" text-anchor="end" x="{config.DAILY_CHART_LEFT - config.DAILY_CHART_AXIS_LABEL_OFFSET}" y="{y + config.DAILY_CHART_AXIS_LABEL_TOP_OFFSET:.1f}">{config.CURRENCY_CODE} {tick_value:,.{config.CHART_CURRENCY_DECIMAL_PLACES}f}</text>'
            )

        for index, day in enumerate(days):
            x = config.DAILY_CHART_LEFT + (
                plot_width / (len(days) - 1) * index
                if len(days) > 1
                else plot_width / config.DAILY_CHART_SINGLE_POINT_DIVISOR
            )
            y = config.DAILY_CHART_TOP + plot_height * (
                1 - daily_revenue[day] / maximum
            )
            points.append(f"{x:.1f},{y:.1f}")
            svg.append(
                f'<circle class="point" cx="{x:.1f}" cy="{y:.1f}" r="{config.DAILY_CHART_POINT_RADIUS}"><title>{escape(day)}: {config.CURRENCY_CODE} {daily_revenue[day]:,.{config.CURRENCY_DECIMAL_PLACES}f}</title></circle>'
            )
            svg.append(
                f'<text class="label" text-anchor="middle" x="{x:.1f}" y="{config.DAILY_CHART_HEIGHT - config.DAILY_CHART_DATE_LABEL_OFFSET}">{escape(day[config.DAILY_CHART_DATE_LABEL_START:])}</text>'
            )

        if len(points) > 1:
            svg.append(f'<polyline class="line" points="{" ".join(points)}"/>')
            # Place the line over gridlines and under the point markers.
            point_elements = [item for item in svg if item.startswith('<circle class="point"')]
            svg = [item for item in svg if not item.startswith('<circle class="point"')]
            svg.extend(point_elements)

    svg.append("</svg>")
    (config.CHART_DIR / config.DAILY_CHART_FILE).write_text(
        "\n".join(svg), encoding=config.SVG_ENCODING
    )


def write_cleaned_csv(rows):
    try:
        with config.CLEANED_FILE.open(
            "w", encoding=config.CSV_OUTPUT_ENCODING, newline=config.CSV_NEWLINE
        ) as destination:
            writer = csv.DictWriter(
                destination,
                fieldnames=config.FIELD_NAMES,
                delimiter=config.CSV_DELIMITER,
            )
            writer.writeheader()
            writer.writerows(rows)
    except PermissionError as error:
        raise PermissionError(
            f"Cannot write {config.CLEANED_FILE}. Close it if it is open in another "
            "app (such as Excel), and check that you have write access to this folder."
        ) from error


def main():
    if not config.INPUT_FILE.exists():
        raise FileNotFoundError(f"Could not find {config.INPUT_FILE}")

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
                datetime.strptime(sale["date"], config.OUTPUT_DATE_FORMAT)
            except ValueError:
                continue
            daily_revenue[sale["date"]] += sale["revenue"]

    total_revenue = sum(region_revenue.values())
    top_region = (
        max(region_revenue, key=region_revenue.get)
        if region_revenue
        else config.SUMMARY_NOT_AVAILABLE
    )
    top_product = (
        max(product_revenue, key=product_revenue.get)
        if product_revenue
        else config.SUMMARY_NOT_AVAILABLE
    )

    print("Sales totals by region:")
    for region in sorted(region_revenue):
        print(
            f"{region}: {config.CURRENCY_CODE} "
            f"{region_revenue[region]:,.{config.CURRENCY_DECIMAL_PLACES}f}"
        )

    print("\nAdditional summary:")
    print(
        f"Total revenue: {config.CURRENCY_CODE} "
        f"{total_revenue:,.{config.CURRENCY_DECIMAL_PLACES}f}"
    )
    print(f"Quantity sold: {quantity_sold}")
    print(f"Top region: {top_region}")
    print(f"Top product by revenue: {top_product}")
    print(f"Rows included in totals: {len(sales)}")
    print(f"Cleaned file: {config.CLEANED_FILE.name}")

    config.CHART_DIR.mkdir(exist_ok=True)
    write_bar_chart(
        config.REGION_CHART_FILE,
        config.BAR_CHART_TITLE,
        region_revenue,
        lambda value: (
            f"{config.CURRENCY_CODE} "
            f"{value:,.{config.CHART_CURRENCY_DECIMAL_PLACES}f}"
        ),
    )
    write_bar_chart(
        config.PRODUCT_CHART_FILE,
        config.PRODUCT_CHART_TITLE,
        product_revenue,
        lambda value: (
            f"{config.CURRENCY_CODE} "
            f"{value:,.{config.CHART_CURRENCY_DECIMAL_PLACES}f}"
        ),
    )
    write_daily_trend_chart(daily_revenue)
    print(f"Charts saved in: {config.CHART_DIR.name}")

    print("\nCleaning notes:")

    if not issues:
        print("No data issues found.")
    else:
        for line_number, field, issue in issues:
            print(f"Line {line_number} - {field}: {issue}")


if __name__ == "__main__":
    main()
