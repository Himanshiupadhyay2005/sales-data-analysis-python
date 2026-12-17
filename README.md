# Sales Data Analysis using Python & SQLite

End-to-end mini analytics pipeline: generate a synthetic sales dataset, load it into **SQLite**, answer business questions with **SQL**, and visualise the results with **Pandas + Matplotlib**.

> **Note:** The data is synthetic (randomly generated with a fixed seed, `random.seed(42)`), so the numbers below demonstrate the pipeline and are not real business findings. Results are reproducible on every run.

## Tech Stack
Python 3 · Pandas · Matplotlib · SQLite (SQL)

## Dataset
300 orders, Jan to Jun 2025, 5 products (Mixer, Juicer, Iron, Heater, Kettle), 2 categories, 4 regions, 120 possible customer IDs. Columns: `order_id, date, product, category, quantity, price, revenue, region, customer_id`.

## Questions Answered (SQL)
```sql
-- Revenue and units by product
SELECT product, SUM(revenue) AS total_revenue, SUM(quantity) AS units_sold
FROM sales GROUP BY product ORDER BY total_revenue DESC;

-- Monthly revenue and order count
SELECT strftime('%Y-%m', date) AS month, SUM(revenue) AS revenue, COUNT(*) AS orders
FROM sales GROUP BY month ORDER BY month;

-- Repeat vs one-time customers
SELECT CASE WHEN n = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
       COUNT(*) AS customers, SUM(rev) AS revenue
FROM (SELECT customer_id, COUNT(*) AS n, SUM(revenue) AS rev
      FROM sales GROUP BY customer_id)
GROUP BY customer_type;
```
More queries (region, category, product x region, average order value) are in `sales_project_final.py`.

## Key Insights (seed = 42)
- **Heater** is the top product by revenue (about Rs 5.05 lakh, 31% of total), ahead of Mixer and Juicer. Kettle is the weakest (about Rs 1.69 lakh).
- **April 2025** was the peak month (about Rs 3.43 lakh, +30.7% vs March). Revenue then fell in May (-16.2%) and June (-22.2%).
- **East** is the top region (about Rs 4.39 lakh) and **North** the lowest, but the gap is only about 13%, which is within what random data produces.
- **Kitchen** category earns slightly more than **Home** (Rs 8.71 lakh vs Rs 7.47 lakh).
- **Repeat customers** (92 of 114) generate about 94% of revenue. Average order value is about Rs 5,394.
- **Recommendation (if this were real data):** prioritise Heater stock before the April peak, and investigate why revenue declined after April.

## Charts
![Top products](output/top_products.png)
![Monthly revenue](output/monthly_revenue.png)
![Revenue by region](output/region_revenue.png)

## How to Run
```bash
pip install -r requirements.txt
python sales_project_final.py
```
This creates `output/sales_data.csv`, `output/sales.db` and the three charts.

## Files
- `sales_project_final.py` — data generation, SQL analysis and charts
- `requirements.txt` — dependencies
- `output/` — CSV, SQLite database and chart images
