# Project 1: Sales Analytics Dashboard (SQL + Python + Power BI)

Synthetic retail data → SQLite star schema → SQL KPI queries → CSVs for Power BI → dashboard image.

```bash
python src/generate_data.py   # creates data/raw/*.csv
python src/run_pipeline.py    # loads DB, runs sql/queries.sql, writes outputs/ and data/processed/fact_sales.csv
```
Then build the interactive report with `powerbi/POWERBI_GUIDE.md`.
See `../docs/PROJECT_REPORT.md` for design, results and limitations, and `../docs/diagrams/` for the architecture and ER diagram.

![dashboard](outputs/dashboard.png)
