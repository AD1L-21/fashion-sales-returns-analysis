"""
Generates the raw dataset for this project.

Northline Apparel is a FICTIONAL UK online clothing store. The data is synthetic
(made with a fixed random seed so results are reproducible), with realistic
patterns and deliberate data-quality problems (duplicates, missing values,
inconsistent text) so the cleaning step is a real exercise.

Run from the repo root:  python python/00_generate_data.py
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)

# ---------- Products ----------
# category: (base price range, unit cost as % of price, base return rate)
categories = {
    "Jackets":     ((45, 120), 0.45, 0.18),
    "Jeans":       ((30, 65),  0.40, 0.34),
    "Dresses":     ((25, 70),  0.38, 0.38),
    "T-Shirts":    ((8, 22),   0.35, 0.12),
    "Hoodies":     ((25, 50),  0.40, 0.15),
    "Trainers":    ((40, 110), 0.50, 0.22),
    "Accessories": ((6, 30),   0.30, 0.06),
}
adjectives = ["Classic", "Essential", "Relaxed", "Slim", "Oversized", "Vintage", "Tech", "Heritage"]
products = []
pid = 1000
for cat, ((lo, hi), cost_pct, _) in categories.items():
    for i in range(12):
        price = round(rng.uniform(lo, hi), 2) - 0.01
        products.append({
            "product_id": f"P{pid}",
            "product_name": f"{rng.choice(adjectives)} {cat.rstrip('s') if cat != 'Accessories' else 'Accessory'} {i+1:02d}",
            "category": cat,
            "unit_price": round(price, 2),
            "unit_cost": round(price * cost_pct * rng.uniform(0.9, 1.1), 2),
        })
        pid += 1
products = pd.DataFrame(products)

# ---------- Customers ----------
regions = ["London", "North West", "Yorkshire", "West Midlands", "South East",
           "Scotland", "North East", "South West", "Wales", "East Midlands"]
region_w = np.array([0.20, 0.13, 0.11, 0.10, 0.14, 0.08, 0.05, 0.08, 0.05, 0.06])
n_customers = 9000
customers = pd.DataFrame({
    "customer_id": [f"C{10000+i}" for i in range(n_customers)],
    "region": rng.choice(regions, n_customers, p=region_w),
    "age_band": rng.choice(["16-24", "25-34", "35-44", "45+"], n_customers, p=[0.34, 0.36, 0.18, 0.12]),
    "signup_channel": rng.choice(["Web", "App"], n_customers, p=[0.6, 0.4]),
})
# loyal customers order more often
activity = rng.pareto(1.6, n_customers) + 1

# ---------- Orders ----------
dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")
month_w = {1: 0.75, 2: 0.7, 3: 0.85, 4: 0.9, 5: 0.95, 6: 1.0, 7: 1.0, 8: 1.05,
           9: 1.0, 10: 1.1, 11: 1.6, 12: 1.5}
day_w = np.array([month_w[d.month] * (1.12 if d.year == 2025 else 1.0) for d in dates])
# Black Friday week spike
for y in (2024, 2025):
    bf = pd.Timestamp(f"{y}-11-01") + pd.offsets.Week(weekday=4) * 4
    mask = (dates >= bf - pd.Timedelta(days=3)) & (dates <= bf + pd.Timedelta(days=3))
    day_w[mask] *= 2.6
day_w /= day_w.sum()

n_orders = 26000
order_dates = rng.choice(dates, n_orders, p=day_w)
cust_idx = rng.choice(n_customers, n_orders, p=activity / activity.sum())
cat_names = list(categories)
cat_w = np.array([0.12, 0.16, 0.13, 0.22, 0.14, 0.10, 0.13])

rows = []
line_id = 1
for o in range(n_orders):
    d = pd.Timestamp(order_dates[o])
    c = customers.iloc[cust_idx[o]]
    channel = c.signup_channel if rng.random() < 0.8 else ("App" if c.signup_channel == "Web" else "Web")
    promo = d.month in (11, 1) or rng.random() < 0.18
    discount = float(rng.choice([0.2, 0.3, 0.4, 0.5], p=[0.35, 0.3, 0.25, 0.1])) if promo else 0.0
    n_items = rng.choice([1, 2, 3, 4, 5], p=[0.42, 0.28, 0.15, 0.09, 0.06])
    if channel == "App":
        n_items = min(n_items + (rng.random() < 0.25), 6)
    for _ in range(n_items):
        cat = rng.choice(cat_names, p=cat_w)
        prod = products[products.category == cat].sample(1, random_state=int(rng.integers(1e9))).iloc[0]
        qty = 1 if rng.random() < 0.85 else 2
        base_rr = categories[cat][2]
        rr = base_rr
        if discount >= 0.4:
            rr += 0.07           # deep discounts -> more impulse buys -> more returns
        if c.age_band == "16-24":
            rr += 0.05
        if n_items >= 4:
            rr += 0.06           # "bracketing" (ordering several sizes)
        returned = rng.random() < rr
        reason = None
        if returned:
            if cat in ("Jeans", "Dresses", "Trainers"):
                reason = rng.choice(["Too small", "Too big", "Not as described", "Changed mind", "Faulty"],
                                    p=[0.33, 0.27, 0.15, 0.18, 0.07])
            else:
                reason = rng.choice(["Too small", "Too big", "Not as described", "Changed mind", "Faulty"],
                                    p=[0.15, 0.15, 0.25, 0.35, 0.10])
        rows.append({
            "line_id": line_id,
            "order_id": f"NL{100000+o}",
            "order_date": d.strftime("%Y-%m-%d"),
            "customer_id": c.customer_id,
            "channel": channel,
            "product_id": prod.product_id,
            "quantity": qty,
            "unit_price": prod.unit_price,
            "discount_pct": discount,
            "returned": "Y" if returned else "N",
            "return_reason": reason,
            "delivery_days": int(max(1, rng.normal(3.2 if c.region not in ("Scotland", "Wales") else 4.4, 1.1))),
        })
        line_id += 1
orders = pd.DataFrame(rows)

# ---------- Inject realistic data-quality issues ----------
dup = orders.sample(frac=0.012, random_state=1)                    # duplicate lines
orders = pd.concat([orders, dup]).sample(frac=1, random_state=2).reset_index(drop=True)
idx = orders.sample(frac=0.03, random_state=3).index
orders.loc[idx, "channel"] = orders.loc[idx, "channel"].str.lower() + " "   # messy casing/whitespace
idx = orders.sample(frac=0.008, random_state=4).index
orders.loc[idx, "delivery_days"] = np.nan                           # missing values
idx = orders.sample(frac=0.15, random_state=5).index
orders.loc[idx, "order_date"] = pd.to_datetime(orders.loc[idx, "order_date"]).dt.strftime("%d/%m/%Y")  # mixed date formats
idx = orders.sample(n=25, random_state=6).index
orders.loc[idx, "quantity"] = 0                                     # invalid quantities
idx = orders[orders.returned == "Y"].sample(n=60, random_state=7).index
orders.loc[idx, "return_reason"] = np.nan                           # returns with no reason logged

products.to_csv(RAW / "products.csv", index=False)
customers.to_csv(RAW / "customers.csv", index=False)
orders.to_csv(RAW / "order_lines.csv", index=False)
print(f"products: {len(products)}, customers: {len(customers)}, order lines: {len(orders)}")
