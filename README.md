# 👕 Online Fashion Sales & Returns Analysis

> An end-to-end analysis of two years of sales for an online clothing store. It looks at what drives profit, why one in four items is sent back, and what the business can do about it.

Online clothing stores have a problem most retailers don't: customers can't try things on, so a lot of what they buy comes back. Every return costs money to process and wipes out the sale. This project takes raw order data from **Northline Apparel**, a made-up UK online fashion store, and works through it from cleaning to recommendations, using **Python** and **SQL**.

![KPI summary](images/01_kpi_summary.png)

---

## 📌 Business Problem

Northline's sales are growing: net revenue was up **12%** in 2025. But about **25% of items sold are returned**, and the business has no clear view of:

- which products actually make money once returns are taken off
- why customers are sending things back
- whether its discounts and promotions are worth what they cost

**Why it matters:** returns cost Northline **£662k in refunded sales** and roughly **£64k in handling costs** over two years. Without understanding the causes, the business keeps paying for the same problems.

**Key stakeholders:** Head of E-commerce, Buying & Merchandising, Marketing, Customer Service, Finance.

---

## 🎯 Objectives & Business Questions

1. Which categories make the most profit **after returns**?
2. Which categories have the highest return rates, and why do customers return them?
3. Do discounts pay for themselves?
4. How seasonal are sales, and what does that mean for planning?
5. How much do repeat customers matter?
6. Are there differences by region, channel (app vs web) or customer age?

---

## 📊 Dataset Overview

| Attribute | Description |
|---|---|
| **Source** | Synthetic dataset made with `python/00_generate_data.py` (fixed seed, so it is fully reproducible) |
| **Business** | Northline Apparel, a **fictional** UK online clothing store |
| **Rows** | 57,939 raw order lines → 57,227 after cleaning |
| **Orders / Customers** | 25,997 orders from 7,477 customers |
| **Time period** | Jan 2024 – Dec 2025 |
| **Geography** | 10 UK regions |
| **Tables** | `order_lines` (one row per item ordered), `products` (84 products, 7 categories), `customers` |
| **Key variables** | Order date, channel, product, category, price, discount, quantity, returned flag, return reason, delivery days, region, age band |
| **Data quality issues (deliberate)** | Duplicate rows, mixed date formats, messy text, missing values, invalid quantities (see [cleaning log](documentation/cleaning_log.md)) |
| **Limitations** | Synthetic data with built-in patterns; profit excludes overheads (staff, marketing, warehouse), so it is profit after product and return costs only |

> ℹ️ The data is generated, not taken from a real company. I built it with realistic patterns (seasonality, sizing issues, discount behaviour) and real-world data problems so I could practise the whole workflow from start to finish.

---

## 🛠️ Tools & Technologies

| Tool | Purpose |
|---|---|
| **Python (pandas)** | Data generation, cleaning, validation checks, derived profit columns |
| **SQL (SQLite)** | All analysis queries: aggregations, CTEs, window functions (`LAG`, `SUM() OVER`, `PARTITION BY`) |
| **Python (matplotlib)** | Charts and KPI summary |
| **Git / GitHub** | Version control and project hosting |

---

## 🔄 Methodology

```
Raw data → Cleaning → Validation → SQL analysis → Visualisation → Insights → Recommendations
```

**1. Cleaning** (`python/01_clean_data.py`)
- Standardised channel text (`"app "` → `"App"`)
- Converted two date formats (`2024-03-25` and `25/03/2024`) into one
- Removed **687 duplicate lines** using `line_id` as the primary key
- Removed **25 lines with a quantity of 0**
- Filled **460 missing delivery times** with the median for that region
- Labelled **60 returns with no reason** as `"Not recorded"`

**2. Validation:** checked every product and customer ID matches a real record, `line_id` is unique, and net revenue is never more than gross revenue.

**3. Derived metrics:** gross revenue, net revenue (after refunds), cost of goods, a £4.50 handling cost per return, and **net profit per line**.

**4. SQL analysis** (`sql/`): seven query files, run by `python/02_run_sql.py`. Full outputs are in [`documentation/sql_results.md`](documentation/sql_results.md).

**5. Visualisation** (`python/03_visualise.py`): charts saved to `images/`.

---

## 📊 Key KPIs

| KPI | 2024 | 2025 | Change |
|---|---|---|---|
| Net revenue (after returns) | £826,825 | £927,120 | **+12.1%** |
| Orders | 12,206 | 13,791 | +13.0% |
| Average order value | £93.15 | £92.75 | −0.4% |
| Return rate (items) | 24.9% | 25.0% | flat |
| Profit after returns | £409,659 | £459,570 | +12.2% |

---

## 🔍 Key Findings

### 1. Jackets make the most profit; jeans and dresses lose the most to returns

![Profit and returns by category](images/03_category_profit_returns.png)

- **What happened:** Jackets made **£220k** profit, the most of any category. Dresses (**43%**) and jeans (**39%**) have by far the highest return rates.
- **Why it matters:** Jeans and dresses alone account for **£304k of the £662k** in refunded sales, which is **46%** of all returns by value.
- **Impact:** Cutting the return rate on just these two categories is the biggest single profit lever the business has.

### 2. Most returns of fitted items are about size

![Return reasons](images/05_return_reasons.png)

- **What happened:** For jeans, dresses and trainers, **61%** of returns are "Too small" or "Too big". For other categories, "Changed mind" is the top reason.
- **Why it matters:** These returns are preventable. They point to unclear size guides, not to bad products.
- **Impact:** Better size guidance (fit notes, size charts, customer reviews on fit) targets the biggest cause of returns directly.

### 3. Deep discounts barely make money

![Discount impact](images/04_discount_impact.png)

- **What happened:** A full-price item makes **£19.21** profit on average. At 40% off it drops to **£4.16**, and at 50% off just **£1.17**. Items bought at 40%+ off are also returned more (**~32%** vs **~24%**).
- **Why it matters:** Deep discounts bring in impulse buyers who send more back, so the business takes a smaller margin *and* more returns.
- **Impact:** Capping most promotions at 20–30% would protect margin with little loss of volume.

### 4. Sales are very seasonal

![Monthly trend](images/02_monthly_trend.png)

- **What happened:** November and December make up **26%** of yearly sales, driven by Black Friday and Christmas. January is the weakest month and has the highest return rate (**28%** in 2025), as gifts come back.
- **Why it matters:** Stock, staffing and the returns team all need to plan around these peaks.
- **Impact:** Extra returns capacity in January and stock planned for Q4 reduce delays and missed sales.

### 5. A small group of loyal customers drives almost half the revenue

![Customer concentration](images/06_customer_concentration.png)

- **What happened:** Customers with 6+ orders are only **12%** of customers but bring in **44%** of revenue. One-time buyers are 31% of customers but only 9% of revenue.
- **Why it matters:** Keeping loyal customers is worth far more than winning one-off buyers.
- **Impact:** A loyalty scheme or early access for repeat customers protects the most valuable revenue.

### 6. Other patterns

- **Big baskets get returned more:** orders with 4+ items have a **29%** return rate vs **~23%** for smaller orders. This suggests "bracketing", where customers order several sizes and keep one.
- **16–24 year olds return the most:** **28%** vs about **23%** for every other age group.
- **App customers spend more:** average order value is **£98.20** on the app vs **£88.72** on the web, with more items per order.
- **Regions perform alike:** return rates are 24–25% everywhere. London is the biggest region by revenue. Scotland and Wales have slower delivery (3.9 days vs 2.7 days) but this doesn't affect returns.

---

## 💼 Business Impact

This analysis changes the question from *"why are returns so high?"* to *"which specific returns can we prevent?"* With it, the business can:

- **Focus returns work where it pays:** jeans and dresses, and size-related reasons
- **Rethink promotions:** keep discounts moderate instead of chasing volume with 40–50% off
- **Plan around the calendar:** stock up for Q4, and staff up the returns team in January
- **Protect its best customers:** the 12% of customers who drive 44% of revenue

---

## 🚀 Recommendations

| Recommendation | Why |
|---|---|
| **Improve size guides for jeans, dresses and trainers** (fit notes, model sizes, "runs small" tags) | 61% of returns in these categories are about size |
| **Cap most promotions at 20–30% off** | 40–50% discounts make under £5 profit per item and get returned more |
| **Flag multi-size orders** (same item in 2+ sizes) and show a fit prompt at checkout | Baskets of 4+ items have the highest return rate |
| **Launch a loyalty scheme** for repeat customers | 12% of customers bring in 44% of revenue |
| **Push the app** (app-only offers, notifications) | App orders are worth ~£9.50 more on average |
| **Plan stock and returns staffing around Q4 and January** | Nov–Dec is 26% of sales; January has the highest return rate |

---

## 🔮 Next Steps

- Build an interactive **Power BI** dashboard on top of the clean data
- **Customer segmentation** (RFM: recency, frequency, monetary value)
- A model to **predict which orders are likely to be returned**
- **Sales forecasting** to plan stock for peak months
- Test the analysis on a **real public dataset** (e.g. the UCI Online Retail dataset)

---

## 📂 Project Structure

```
fashion-sales-returns-analysis/
│
├── data/
│   ├── raw/                  # Generated raw data (with quality issues)
│   └── clean/                # Cleaned data used for analysis
├── sql/                      # 7 analysis queries
├── python/
│   ├── 00_generate_data.py   # Creates the raw dataset
│   ├── 01_clean_data.py      # Cleaning + validation
│   ├── 02_run_sql.py         # Loads SQLite and runs every query
│   └── 03_visualise.py       # Builds the charts
├── images/                   # Charts used in this README
├── documentation/
│   ├── cleaning_log.md
│   └── sql_results.md
├── requirements.txt
└── README.md
```

### ▶️ How to run it

```bash
pip install -r requirements.txt
python python/00_generate_data.py
python python/01_clean_data.py
python python/02_run_sql.py
python python/03_visualise.py
```

---

## ⭐ Skills Demonstrated

`Python` `pandas` `SQL` `Window Functions` `CTEs` `Data Cleaning` `Data Validation` `KPI Development` `Data Visualisation` `matplotlib` `Business Analysis` `Storytelling with Data`

---

## 📚 Key Takeaways

The most useful finding wasn't the biggest number. It was the *reason* behind it. A 25% return rate on its own just sounds bad. Broken down, it becomes something the business can act on: most of it comes from two categories, most of that is about size, and deep discounts make it worse.

This project also showed me how much of analysis is cleaning. Mixed date formats and duplicate rows looked like small problems, but leaving them in would have changed the results.
