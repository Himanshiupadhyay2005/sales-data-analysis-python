"""Sales Data Analysis using Python & SQLite.

Generates a synthetic appliance-sales dataset (fixed seed, so results are
reproducible), stores it in SQLite, runs SQL queries and saves charts.
Run:  python sales_project_final.py
"""
import os
import random
import sqlite3
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

SEED = 42
N_ORDERS = 300
START = datetime(2025, 1, 1)
DAYS = 180  # Jan 1 - Jun 30 2025, so every month is complete
OUT_DIR = "output"

PRODUCTS = ["Mixer", "Juicer", "Iron", "Heater", "Kettle"]
PRICE_MAP = {"Mixer": 2500, "Juicer": 1800, "Iron": 1200, "Heater": 2200, "Kettle": 900}
CATEGORIES = {"Mixer": "Kitchen", "Juicer": "Kitchen", "Iron": "Home",
              "Heater": "Home", "Kettle": "Kitchen"}
REGIONS = ["North", "South", "East", "West"]


def generate_data():
    random.seed(SEED)
    rows = []
    for i in range(1, N_ORDERS + 1):
        date = START + timedelta(days=random.randint(0, DAYS))
        product = random.choice(PRODUCTS)
        qty = random.randint(1, 5)
        price = PRICE_MAP[product] + random.randint(-100, 300)
        rows.append({
            "order_id": f"ORD{i:04d}",
            "date": date.strftime("%Y-%m-%d"),
            "product": product,
            "category": CATEGORIES[product],
            "quantity": qty,
            "price": price,
            "revenue": qty * price,
            "region": random.choice(REGIONS),
            "customer_id": f"CUST{random.randint(1, 120):03d}",
        })
    return pd.DataFrame(rows)


QUERIES = {
    "top_products": """
        SELECT product, SUM(revenue) AS total_revenue, SUM(quantity) AS units_sold
        FROM sales GROUP BY product ORDER BY total_revenue DESC;""",
    "monthly": """
        SELECT strftime('%Y-%m', date) AS month, SUM(revenue) AS revenue,
               COUNT(*) AS orders
        FROM sales GROUP BY month ORDER BY month;""",
    "region": """
        SELECT region, SUM(revenue) AS revenue, COUNT(*) AS orders
        FROM sales GROUP BY region ORDER BY revenue DESC;""",
    "category": """
        SELECT category, SUM(revenue) AS revenue
        FROM sales GROUP BY category ORDER BY revenue DESC;""",
    "customers": """
        SELECT CASE WHEN n = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
               COUNT(*) AS customers, SUM(rev) AS revenue
        FROM (SELECT customer_id, COUNT(*) AS n, SUM(revenue) AS rev
              FROM sales GROUP BY customer_id)
        GROUP BY customer_type;""",
    "product_region": """
        SELECT product, region, SUM(revenue) AS revenue
        FROM sales GROUP BY product, region;""",
    "aov": "SELECT ROUND(AVG(revenue), 0) AS avg_order_value, SUM(revenue) AS total_revenue FROM sales;",
}


def run_queries(conn):
    return {name: pd.read_sql(sql, conn) for name, sql in QUERIES.items()}


def save_bar(df, x, y, title, xlabel, path):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(df[x], df[y], color="#1f77b4")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Revenue (INR)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def make_charts(res):
    os.makedirs(OUT_DIR, exist_ok=True)
    save_bar(res["top_products"], "product", "total_revenue", "Revenue by Product",
             "Product", f"{OUT_DIR}/top_products.png")
    save_bar(res["region"], "region", "revenue", "Revenue by Region",
             "Region", f"{OUT_DIR}/region_revenue.png")

    m = res["monthly"]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(m["month"], m["revenue"], marker="o")
    ax.set_ylim(bottom=0)
    ax.set_title("Monthly Revenue")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (INR)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    plt.setp(ax.get_xticklabels(), rotation=45)
    fig.tight_layout()
    fig.savefig(f"{OUT_DIR}/monthly_revenue.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    df = generate_data()
    df.to_csv(f"{OUT_DIR}/sales_data.csv", index=False)

    conn = sqlite3.connect(f"{OUT_DIR}/sales.db")
    try:
        df.to_sql("sales", conn, if_exists="replace", index=False)
        res = run_queries(conn)
    finally:
        conn.close()

    m = res["monthly"].copy()
    m["mom_growth_%"] = m["revenue"].pct_change().mul(100).round(1)

    print("Top products:\n", res["top_products"], "\n")
    print("Monthly revenue:\n", m, "\n")
    print("Revenue by region:\n", res["region"], "\n")
    print("Category:\n", res["category"], "\n")
    print("Customers:\n", res["customers"], "\n")
    print("Overall:\n", res["aov"], "\n")
    pv = res["product_region"].pivot(index="product", columns="region", values="revenue")
    print("Product x Region:\n", pv, "\n")

    make_charts(res)
    print(f"Done. CSV, DB and charts saved in ./{OUT_DIR}/")


if __name__ == "__main__":
    main()
