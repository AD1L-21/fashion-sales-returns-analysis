"""
Step 3 - Build the charts used in the README (saved to /images).

Run from the repo root:  python python/03_visualise.py
"""
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from pathlib import Path

IMG = Path("images")
IMG.mkdir(exist_ok=True)
db = sqlite3.connect("data/northline.db")
q = lambda sql: pd.read_sql_query(sql, db)

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#c9c9c9"
INK, INK2 = "#191919", "#666666"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GREY,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#eeeeee", "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.dpi": 150, "savefig.bbox": "tight",
})
gbp = FuncFormatter(lambda x, _: f"£{x/1000:,.0f}k")

def title(ax, main, sub):
    ax.set_title(main, loc="left", fontsize=14, fontweight="bold", color=INK, pad=24)
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=10, color=INK2)

# ---------- 1. KPI summary tiles ----------
k = q(open("sql/01_kpi_overview.sql").read())
k24, k25 = k.iloc[0], k.iloc[1]
growth = (k25.net_revenue / k24.net_revenue - 1) * 100
tiles = [
    ("Net revenue 2025", f"£{k25.net_revenue/1e6:.2f}m", f"+{growth:.1f}% vs 2024"),
    ("Orders 2025", f"{int(k25.orders):,}", f"+{(k25.orders/k24.orders-1)*100:.1f}% vs 2024"),
    ("Avg order value", f"£{k25.avg_order_value:.2f}", f"£{k24.avg_order_value:.2f} in 2024"),
    ("Return rate", f"{k25.return_rate_pct:.1f}%", "1 in 4 items sent back"),
    ("Profit after returns", f"£{k25.net_profit/1e3:,.0f}k", f"{k25.net_margin_pct:.1f}% of net revenue"),
]
fig, axes = plt.subplots(1, 5, figsize=(16, 2.6))
for ax, (label, value, note) in zip(axes, tiles):
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc="#f9f9f9", ec="#e3e3e3", lw=1))
    ax.text(0.08, 0.75, label, fontsize=11, color=INK2, transform=ax.transAxes)
    ax.text(0.08, 0.38, value, fontsize=24, fontweight="bold", color=INK, transform=ax.transAxes)
    ax.text(0.08, 0.13, note, fontsize=10, color=INK2, transform=ax.transAxes)
fig.savefig(IMG / "01_kpi_summary.png"); plt.close(fig)

# ---------- 2. Monthly net revenue, 2024 vs 2025 ----------
m = q(open("sql/07_monthly_trend.sql").read())
m["year"], m["mon"] = m.month.str[:4], m.month.str[5:].astype(int)
fig, ax = plt.subplots(figsize=(11, 5))
labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
for yr, col in (("2024", GREY), ("2025", BLUE)):
    d = m[m.year == yr]
    ax.plot(d.mon, d.net_revenue, color=col, lw=2.2, marker="o", ms=5)
    ax.text(12.2, d.net_revenue.iloc[-1], yr, color=INK, va="center", fontsize=11, fontweight="bold")
ax.set_xticks(range(1, 13), labels); ax.yaxis.set_major_formatter(gbp); ax.set_xlim(0.7, 12.8)
ax.annotate("Black Friday + Christmas\nNov + Dec = 26% of yearly sales", xy=(11.5, 115000), xytext=(7.6, 125000),
            fontsize=10, color=INK2, arrowprops=dict(arrowstyle="->", color=INK2))
ax.annotate("January slump:\nlowest sales, highest returns", xy=(1, 38500), xytext=(1.6, 95000),
            fontsize=10, color=INK2, arrowprops=dict(arrowstyle="->", color=INK2))
title(ax, "Sales are highly seasonal", "Net revenue (after returns) by month")
fig.savefig(IMG / "02_monthly_trend.png"); plt.close(fig)

# ---------- 3. Category: profit vs return rate ----------
c = q(open("sql/02_category_performance.sql").read()).sort_values("net_profit")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
a1.barh(c.category, c.net_profit, color=BLUE, height=0.6)
a1.xaxis.set_major_formatter(gbp); a1.set_xlim(0, c.net_profit.max()*1.15)
for y, v in enumerate(c.net_profit):
    a1.text(v + 3000, y, f"£{v/1000:,.0f}k", va="center", fontsize=10, color=INK)
title(a1, "Profit by category", "Profit after returns, 2024–25")
cols = [ORANGE if r > 30 else GREY for r in c.return_rate_pct]
a2.barh(c.category, c.return_rate_pct, color=cols, height=0.6)
a2.axvline(c.return_rate_pct.mean(), color=INK2, ls="--", lw=1)
for y, v in enumerate(c.return_rate_pct):
    a2.text(v + 0.6, y, f"{v:.0f}%", va="center", fontsize=10, color=INK)
a2.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
title(a2, "Return rate by category", "Orange = over 30% returned · dashed line = average")
fig.tight_layout(); fig.savefig(IMG / "03_category_profit_returns.png"); plt.close(fig)

# ---------- 4. Discount impact ----------
dsc = q(open("sql/04_discount_impact.sql").read())
fig, ax = plt.subplots(figsize=(9, 4.8))
cols = [BLUE if p > 5 else ORANGE for p in dsc.profit_per_line]
ax.bar(dsc.discount, dsc.profit_per_line, color=cols, width=0.55)
for x, (v, r) in enumerate(zip(dsc.profit_per_line, dsc.return_rate_pct)):
    ax.text(x, v + 0.4, f"£{v:.2f}", ha="center", fontsize=11, fontweight="bold", color=INK)
    ax.text(x, -1.6, f"{r:.0f}% returned", ha="center", fontsize=9, color=INK2)
ax.set_ylim(-2.4, 22); ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"£{x:.0f}"))
ax.set_xlabel("Discount level", labelpad=18)
title(ax, "Deep discounts barely make money", "Average profit per item sold, by discount level")
fig.savefig(IMG / "04_discount_impact.png"); plt.close(fig)

# ---------- 5. Return reasons (fit-sensitive categories) ----------
rr = q(open("sql/03_return_reasons.sql").read())
fit = rr[(rr.category_group == "Fit-sensitive") & (rr.return_reason != "Not recorded")].sort_values("pct_of_group_returns")
fig, ax = plt.subplots(figsize=(9, 4.2))
cols = [ORANGE if r in ("Too small", "Too big") else GREY for r in fit.return_reason]
ax.barh(fit.return_reason, fit.pct_of_group_returns, color=cols, height=0.6)
for y, v in enumerate(fit.pct_of_group_returns):
    ax.text(v + 0.6, y, f"{v:.0f}%", va="center", fontsize=10, color=INK)
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
title(ax, "6 in 10 jeans, dress and trainer returns are about size",
      "Share of returns by reason – Jeans, Dresses, Trainers")
fig.savefig(IMG / "05_return_reasons.png"); plt.close(fig)

# ---------- 6. Customer concentration ----------
cg = q(open("sql/06_customer_behaviour.sql").read().split(";")[0])
fig, ax = plt.subplots(figsize=(9, 4.6))
x = range(len(cg)); w = 0.36
ax.bar([i - w/2 - 0.01 for i in x], cg.pct_of_customers, w, color=GREY, label="% of customers")
ax.bar([i + w/2 + 0.01 for i in x], cg.pct_of_revenue, w, color=BLUE, label="% of revenue")
for i, (a, b) in enumerate(zip(cg.pct_of_customers, cg.pct_of_revenue)):
    ax.text(i - w/2, a + 0.8, f"{a:.0f}%", ha="center", fontsize=10, color=INK)
    ax.text(i + w/2, b + 0.8, f"{b:.0f}%", ha="center", fontsize=10, color=INK)
ax.set_xticks(list(x), cg.customer_group)
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
ax.legend(frameon=False, loc="upper left")
title(ax, "12% of customers bring in 44% of revenue", "Customers grouped by number of orders, 2024–25")
fig.savefig(IMG / "06_customer_concentration.png"); plt.close(fig)

db.close()
print("Charts saved to /images:", sorted(p.name for p in IMG.glob("*.png")))
