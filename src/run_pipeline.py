"""ETL + analysis: CSV -> SQLite -> SQL KPIs -> CSVs for Power BI -> dashboard PNG."""
import re, sqlite3
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
RAW, PROC, OUT, SQL = BASE / "data/raw", BASE / "data/processed", BASE / "outputs", BASE / "sql"
PROC.mkdir(exist_ok=True, parents=True); OUT.mkdir(exist_ok=True, parents=True)

# 1. Load (Extract + Load)
con = sqlite3.connect(":memory:")
con.executescript((SQL / "schema.sql").read_text())
for t in ["customers", "products", "orders", "order_items"]:
    df = pd.read_csv(RAW / f"{t}.csv")
    df.to_sql(t, con, if_exists="append", index=False)

# 2. Data-quality checks
assert pd.read_sql("SELECT COUNT(*) n FROM orders WHERE customer_id NOT IN (SELECT customer_id FROM customers)", con).n[0] == 0
assert pd.read_sql("SELECT COUNT(*) n FROM fact_sales WHERE revenue < 0", con).n[0] == 0
print("Data-quality checks passed")

# 3. Run each named query
blocks = re.split(r"-- name:\s*(\w+)\s*\n", (SQL / "queries.sql").read_text())[1:]
res = {}
for name, q in zip(blocks[::2], blocks[1::2]):
    res[name] = pd.read_sql(q, con)
    res[name].to_csv(OUT / f"{name}.csv", index=False)
    print(f"\n== {name} ==\n{res[name].head(8).to_string(index=False)}")

# 4. Export denormalised fact table for Power BI
pd.read_sql("SELECT * FROM fact_sales", con).to_csv(PROC / "fact_sales.csv", index=False)

# 5. Dashboard image
fig, ax = plt.subplots(2, 2, figsize=(14, 9))
m = res["monthly_revenue_mom"]
ax[0, 0].plot(m.year_month, m.revenue, color="#0b6e4f"); ax[0, 0].set_title("Monthly revenue")
ax[0, 0].set_xticks(range(0, len(m), 6)); ax[0, 0].set_xticklabels(m.year_month[::6], rotation=45)
c = res["category_margin"]
ax[0, 1].bar(c.category, c.margin_pct, color="#2a9d8f"); ax[0, 1].set_title("Profit margin % by category")
rs = res["region_segment_revenue"].pivot(index="region", columns="segment", values="revenue")
rs.plot(kind="bar", ax=ax[1, 0], stacked=True); ax[1, 0].set_title("Revenue by region & segment"); ax[1, 0].tick_params(axis="x", rotation=0); ax[1, 0].legend(loc="upper left", fontsize=8, title="segment", title_fontsize=8)
d = res["discount_band_effect"]
ax[1, 1].bar(d.discount_band, d.margin_pct, color="#e76f51"); ax[1, 1].set_title("Margin % by discount band")
for a in ax.flat:
    a.spines[["top", "right"]].set_visible(False)
fig.suptitle("Sales Analytics Dashboard (synthetic data)", fontsize=15, weight="bold")
fig.tight_layout(); fig.savefig(OUT / "dashboard.png", dpi=150)
print("\nSaved", OUT / "dashboard.png")
