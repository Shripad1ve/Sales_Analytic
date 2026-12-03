"""Generate a reproducible SYNTHETIC retail sales dataset (no real data used)."""
import numpy as np, pandas as pd
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)

# Customers
n_cust = 800
customers = pd.DataFrame({
    "customer_id": range(1, n_cust + 1),
    "region": rng.choice(["North", "South", "East", "West"], n_cust, p=[.25, .30, .20, .25]),
    "segment": rng.choice(["Consumer", "Corporate", "Small Business"], n_cust, p=[.55, .25, .20]),
    "signup_date": pd.to_datetime("2022-01-01") + pd.to_timedelta(rng.integers(0, 700, n_cust), unit="D"),
})
customers["signup_date"] = customers["signup_date"].dt.strftime("%Y-%m-%d")

# Products
cats = {"Electronics": (400, .70), "Furniture": (250, .62), "Office Supplies": (40, .50), "Software": (120, .30)}
rows = []
pid = 1
for cat, (price, cost_ratio) in cats.items():
    for _ in range(12):
        p = round(price * rng.uniform(.6, 1.6), 2)
        rows.append((pid, cat, p, round(p * cost_ratio * rng.uniform(.9, 1.1), 2)))
        pid += 1
products = pd.DataFrame(rows, columns=["product_id", "category", "unit_price", "unit_cost"])

# Orders (2023-01 .. 2025-12): upward trend + Q4 seasonality
months = pd.period_range("2023-01", "2025-12", freq="M")
orders, items = [], []
oid = 1
for i, m in enumerate(months):
    base = 90 + i * 3
    season = 1.35 if m.month in (11, 12) else (0.9 if m.month in (2, 3) else 1.0)
    for _ in range(int(base * season)):
        day = int(rng.integers(1, m.days_in_month + 1))
        disc = float(rng.choice([0, .05, .10, .15, .20], p=[.45, .25, .15, .10, .05]))
        orders.append((oid, int(rng.integers(1, n_cust + 1)), f"{m.year}-{m.month:02d}-{day:02d}", disc))
        for p in rng.choice(products.product_id, int(rng.integers(1, 4)), replace=False):
            items.append((oid, int(p), int(rng.integers(1, 5))))
        oid += 1

pd.DataFrame(orders, columns=["order_id", "customer_id", "order_date", "discount_pct"]).to_csv(RAW / "orders.csv", index=False)
pd.DataFrame(items, columns=["order_id", "product_id", "quantity"]).to_csv(RAW / "order_items.csv", index=False)
customers.to_csv(RAW / "customers.csv", index=False)
products.to_csv(RAW / "products.csv", index=False)
print(f"Generated {len(customers)} customers, {len(products)} products, {len(orders)} orders, {len(items)} order lines -> {RAW}")
