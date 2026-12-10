from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "messy_sales.csv"
CLEANED_FILE = BASE_DIR / "messy_sales_cleaned.csv"
CHART_DIR = BASE_DIR / "sales_charts"

REGION_CHART_FILE = "sales_by_region.svg"
PRODUCT_CHART_FILE = "sales_by_product.svg"
DAILY_CHART_FILE = "daily_sales_trend.svg"

CSV_INPUT_ENCODING = "utf-8-sig"
CSV_OUTPUT_ENCODING = "utf-8-sig"
CSV_NEWLINE = ""
CSV_DELIMITER = ","
SVG_ENCODING = "utf-8"
FIRST_DATA_LINE_NUMBER = 2

DATE_FIELD = "Date"
ORDER_ID_FIELD = "Order_ID"
REGION_FIELD = "Region"
SALESPERSON_FIELD = "Salesperson"
PRODUCT_FIELD = "Product"
CATEGORY_FIELD = "Category"
QUANTITY_FIELD = "Quantity"
UNIT_PRICE_FIELD = "Unit_Price"
FIELD_NAMES = (
    DATE_FIELD,
    ORDER_ID_FIELD,
    REGION_FIELD,
    SALESPERSON_FIELD,
    PRODUCT_FIELD,
    CATEGORY_FIELD,
    QUANTITY_FIELD,
    UNIT_PRICE_FIELD,
)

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

DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")
OUTPUT_DATE_FORMAT = "%Y-%m-%d"
CURRENCY_CODE = "GBP"
CURRENCY_SYMBOL = "£"
PRICE_THOUSANDS_SEPARATOR = ","
CURRENCY_DECIMAL_PLACES = 2
CHART_CURRENCY_DECIMAL_PLACES = 0
PRICE_DECIMAL_PLACES = 2
SUMMARY_NOT_AVAILABLE = "N/A"
ISSUE_MISSING = "missing"
ISSUE_INFERRED_NUMBER_WORD = "inferred number word"
ISSUE_INVALID_DATE = "invalid date left unchanged"
ISSUE_INVALID_QUANTITY = "invalid quantity left unchanged"
ISSUE_INVALID_PRICE = "invalid price left unchanged"
ISSUE_INFERRED_CATEGORY = "inferred from product"
ISSUE_DUPLICATE_ORDER_ID = "duplicate row excluded"

SVG_NAMESPACE = "http://www.w3.org/2000/svg"
CHART_TICK_COUNT = 5

BAR_CHART_TITLE = "Revenue by region"
PRODUCT_CHART_TITLE = "Revenue by product"
BAR_CHART_WIDTH = 900
BAR_CHART_LEFT = 220
BAR_CHART_RIGHT = 95
BAR_CHART_TOP = 80
BAR_CHART_BOTTOM = 55
BAR_CHART_ROW_HEIGHT = 46
BAR_CHART_TITLE_Y = 38
BAR_CHART_BAR_HEIGHT = 25
BAR_CHART_BAR_RADIUS = 3
BAR_CHART_GRID_TOP_OFFSET = 12
BAR_CHART_GRID_BOTTOM_OFFSET = 35
BAR_CHART_TICK_LABEL_BOTTOM_OFFSET = 14
BAR_CHART_LABEL_LEFT_OFFSET = 12
BAR_CHART_LABEL_TOP_OFFSET = 19
BAR_CHART_VALUE_LEFT_OFFSET = 7
BAR_CHART_VALUE_TOP_OFFSET = 18
BAR_CHART_CSS = (
    "text{font-family:Arial,sans-serif;fill:#253247}"
    ".title{font-size:22px;font-weight:bold}"
    ".label{font-size:14px}.value{font-size:13px}"
    ".grid{stroke:#dbe2ea;stroke-width:1}.bar{fill:#3274a1}"
)
BAR_CHART_NO_DATA_LABEL = "No usable data"

DAILY_CHART_TITLE = "Daily sales revenue"
DAILY_CHART_WIDTH = 900
DAILY_CHART_HEIGHT = 430
DAILY_CHART_LEFT = 75
DAILY_CHART_RIGHT = 35
DAILY_CHART_TOP = 75
DAILY_CHART_BOTTOM = 75
DAILY_CHART_TITLE_Y = 38
DAILY_CHART_AXIS_LABEL_OFFSET = 8
DAILY_CHART_AXIS_LABEL_TOP_OFFSET = 4
DAILY_CHART_DATE_LABEL_OFFSET = 35
DAILY_CHART_DATE_LABEL_START = 5
DAILY_CHART_SINGLE_POINT_DIVISOR = 2
DAILY_CHART_POINT_RADIUS = 4
DAILY_CHART_CSS = (
    "text{font-family:Arial,sans-serif;fill:#253247}"
    ".title{font-size:22px;font-weight:bold}"
    ".label{font-size:12px}.grid{stroke:#dbe2ea;stroke-width:1}"
    ".line{fill:none;stroke:#3274a1;stroke-width:3}.point{fill:#3274a1}"
)
DAILY_CHART_NO_DATA_LABEL = "No usable dated sales"
