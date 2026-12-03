# Power BI build guide (Project 1)

Power BI Desktop is free (Windows only). On Mac/Linux, use the web version of Power BI via a free work/school account, or Metabase / Looker Studio with the same CSVs.

## 1. Load data
1. Run the pipeline so `data/processed/fact_sales.csv` exists.
2. Power BI Desktop → **Home → Get data → Text/CSV** → pick `fact_sales.csv` → **Transform Data**.
3. In Power Query: set `order_date` to *Date*, `revenue`, `cost`, `profit` to *Fixed decimal*, `quantity` to *Whole number*. Close & Apply.
4. Load `customers.csv` and `products.csv` from `data/raw` too if you want a dimension-style model (join on `customer_id`, `product_id`).

## 2. Date table (needed for time intelligence)
Modeling → **New table**:
```DAX
DimDate =
ADDCOLUMNS(
    CALENDAR(DATE(2023,1,1), DATE(2025,12,31)),
    "Year", YEAR([Date]),
    "MonthNo", MONTH([Date]),
    "Month", FORMAT([Date], "MMM"),
    "YearMonth", FORMAT([Date], "YYYY-MM")
)
```
Relate `DimDate[Date]` → `fact_sales[order_date]` (many-to-one). Mark as date table.

## 3. Measures
```DAX
Total Revenue = SUM(fact_sales[revenue])
Total Profit  = SUM(fact_sales[profit])
Profit Margin % = DIVIDE([Total Profit], [Total Revenue])
Orders = DISTINCTCOUNT(fact_sales[order_id])
Customers = DISTINCTCOUNT(fact_sales[customer_id])
Avg Order Value = DIVIDE([Total Revenue], [Orders])

Revenue LY = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(DimDate[Date]))
Revenue YoY % = DIVIDE([Total Revenue] - [Revenue LY], [Revenue LY])
Revenue YTD = TOTALYTD([Total Revenue], DimDate[Date])
Revenue MoM % =
VAR prev = CALCULATE([Total Revenue], DATEADD(DimDate[Date], -1, MONTH))
RETURN DIVIDE([Total Revenue] - prev, prev)

Revenue Share % =
DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALL(fact_sales[category])))
```

## 4. Report pages
| Page | Visuals |
|---|---|
| Executive summary | KPI cards (Revenue, Profit, Margin %, Orders, AOV), line chart revenue by month, YoY % card |
| Product & margin | Clustered bar revenue by category, column margin % by category, matrix category × region |
| Customers | Treemap revenue by segment, table top 10 customers, map/bar by region |
| Discount impact | Column AOV and margin % by discount band (build a calculated column for the band) |

Add slicers for Year, Region, Segment, Category. Use one colour palette, sort months chronologically and add titles that state the takeaway (for example "Q4 drives about 40% more revenue than average").

## 5. Insights from this dataset (synthetic)
- Revenue grew from about $1.35M (2023) to $2.28M (2025), with a November–December spike of about 1.4× the monthly average.
- Software has the highest margin (69%) and Electronics the lowest (28%) despite the highest revenue.
- Orders with a discount above 10% have a margin of 29.9%, against 41.2% with no discount.

## 6. Publish / share
Save as `Sales_Analytics.pbix` in this folder and commit it (it is small). Add a screenshot to `outputs/powerbi_screenshot.png` for the README.
