# Day 2 — SQL: Query the Source (Step-by-Step)

**Goal:** Take the 3 raw CSVs into a real database, JOIN them, and answer 3 analytical questions. By end of day you must have:

1. `sqlquery.sql` — your full SQL script with every query
2. `sales_joined.csv` (or `jointable.csv`) — the merged dataset, exported
3. A short list of business answers (top stores, top products, declining stores)

This is the day you **stop being an Excel user and start being a data analyst.** SQL is what powers every real reporting tool — Power BI, Tableau, Looker, dashboards everywhere.

---

## STEP 1 — Choose Your SQL Tool

Pick ONE of these (any works):

| Tool | Best for |
|---|---|
| **DB Browser for SQLite** | Easiest — free GUI, no install pain |
| **MySQL Workbench** | If you already know MySQL |
| **Python `sqlite3` module** | If you prefer code over GUI |
| **PostgreSQL + pgAdmin** | Industry-grade, slight overkill for Day 2 |

> **Recommendation:** Use **MySQL Workbench** if installed, otherwise **DB Browser for SQLite**. Both run on Windows in 2 minutes.

### Explanation
- A **database** is just a smart container for tables. Unlike CSVs, you can query it instantly with SQL.
- We pick SQLite/MySQL because:
  - Free
  - No server setup needed (SQLite) or 1-click install (MySQL)
  - Same SQL syntax as the big ones

---

## STEP 2 — Create the Database

In MySQL Workbench / phpMyAdmin:

```sql
CREATE DATABASE RetailCo;
USE RetailCo;
```

In SQLite (DB Browser): just `File → New Database → save as RetailCo.db`.

### Explanation
- `CREATE DATABASE` makes an empty container
- `USE RetailCo` tells SQL "every query I run now belongs to this database"
- Think of it like creating a new folder for your project

---

## STEP 3 — Import All 3 CSV Files as Tables

### In MySQL Workbench
`Server → Data Import` → "Import from Self-Contained File" → pick the CSV → set target table name.

Or via the **Table Data Import Wizard** (right-click the database → Table Data Import Wizard):

1. Import `sales.csv` → table name `sales`
2. Import `products.csv` → table name `products`
3. Import `stores.csv` → table name `stores`

### In DB Browser for SQLite
`File → Import → Table from CSV file`. Same — once per file.

### Verify

```sql
SELECT * FROM sales;
SELECT * FROM products;
SELECT * FROM stores;
```

You should see 281 / 15 / 12 rows respectively.

### Explanation
- Each CSV becomes a **table** in the database
- A table is exactly like an Excel sheet but the database engine indexes it for fast queries
- The 3 `SELECT *` queries are just sanity checks — "did the import actually work?"

---

## STEP 4 — Understand the Relationships (Before Joining)

Before writing any JOIN, sketch the relationships:

```
   sales (281 rows)
   ├─── store_id ───► stores (12 rows)
   └─── product_id ─► products (15 rows)
```

- `sales` is the **fact table** (transactions = facts about the business)
- `stores` and `products` are **dimension tables** (descriptive info)
- The "key" columns (`store_id`, `product_id`) are what link them

### Explanation
- This is called a **star schema** — fact table in the middle, dimensions around it
- Every reporting system in the world uses this pattern
- A JOIN says: "for each sale, find me the matching store info and matching product info"

---

## STEP 5 — Write the Master JOIN Query

Now combine all 3 tables into one query.

```sql
SELECT
    s.transaction_id,
    s.sale_date,

    s.store_id,
    st.store_name,
    st.city,
    st.region,
    st.manager,

    s.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.supplier,

    s.quantity,
    s.unit_price,
    s.discount_pct,
    s.revenue,

    s.salesperson

FROM sales s
JOIN stores   st ON s.store_id   = st.store_id
JOIN products p  ON s.product_id = p.product_id;
```

### Explanation

- `s`, `st`, `p` are **aliases** — short nicknames so you don't have to type the full table name everywhere
- `JOIN stores st ON s.store_id = st.store_id` means:
  - "For each row in `sales`, find the row in `stores` where the `store_id` matches"
- This is doing in 1 query what XLOOKUP did manually on Day 1
- You should see **278–280 rows** (a few will be missing because some `store_id` values are blank in the raw data — that's a known issue)

---

## STEP 6 — Save the Join as a Permanent Table

Don't re-run the JOIN every time — **materialise it** into a new table:

```sql
CREATE TABLE sales_joined AS
SELECT
    s.transaction_id, s.sale_date,
    s.store_id, st.store_name, st.city, st.region, st.manager,
    s.product_id, p.product_name, p.category, p.subcategory, p.supplier,
    s.quantity, s.unit_price, s.discount_pct, s.revenue,
    s.salesperson
FROM sales s
JOIN stores   st ON s.store_id   = st.store_id
JOIN products p  ON s.product_id = p.product_id;
```

### Explanation
- `CREATE TABLE ... AS SELECT ...` creates a new physical table from a query result
- Now `sales_joined` exists in the database — you can query it like any other table
- This is the table you'll **export as `sales_joined.csv` for Day 3**

---

## STEP 7 — Total Revenue per Store (Question 1)

```sql
SELECT
    st.store_id,
    st.store_name,
    st.region,
    SUM(s.revenue) AS total_revenue
FROM sales s
JOIN stores st ON s.store_id = st.store_id
GROUP BY st.store_id, st.store_name, st.region
ORDER BY total_revenue DESC;
```

### Explanation

- `SUM(s.revenue)` adds up all the revenue values
- `GROUP BY` says: "do that SUM once *per* store" instead of one big total
- `ORDER BY total_revenue DESC` puts the biggest stores first

### Expected result (top vs bottom)

| Rank | Store | Region | Revenue |
|---|---|---|---|
| 1 | LA Flagship | West | ~$42,011 |
| 2 | Downtown Flagship | North East | ~$32,950 |
| 3 | Midtown Outpost | NorthEast | ~$30,749 |
| … | … | … | … |
| 11 | Brooklyn Hub | north east | ~$8,526 |

> Notice the region column shows `NorthEast`, `north east`, `mid west` — that's the **inconsistent region casing** issue. You'll fix it next step.

---

## STEP 8 — Standardise Region Names (In-Place Fix)

The raw `stores` table has region spelled 4 different ways. Fix it:

```sql
SET SQL_SAFE_UPDATES = 0;  -- MySQL only — allows updates without WHERE-on-PK

UPDATE stores
SET region = CASE
    WHEN LOWER(TRIM(region)) IN ('north east', 'northeast')
        THEN 'North East'
    WHEN LOWER(TRIM(region)) IN ('mid west', 'midwest')
        THEN 'Midwest'
    WHEN LOWER(TRIM(region)) = 'west'
        THEN 'West'
    ELSE region
END;

SELECT * FROM stores;  -- verify
```

### Explanation

- `LOWER(TRIM(region))` → lowercases and strips spaces so `"NorthEast"`, `"north east"`, `"north east "` all collapse to `"north east"` before comparison
- `CASE WHEN ... THEN ... ELSE ... END` is SQL's IF/ELSE
- `UPDATE ... SET column = CASE` rewrites the column with the cleaned value
- After this query, all 12 stores have one of exactly **3** region values: `North East`, `Midwest`, `West`

> This is your **first taste of cleaning in SQL.** Day 5 does it more thoroughly, but this prevents broken GROUP BY counts today.

---

## STEP 9 — Top 3 Products by Revenue in Each Region (Question 2)

This is the **showcase query** — uses a CTE + window function. Don't be scared:

```sql
WITH product_sales AS (
    SELECT
        st.region,
        p.product_name,
        SUM(s.revenue) AS total_revenue
    FROM sales s
    JOIN stores   st ON s.store_id   = st.store_id
    JOIN products p  ON s.product_id = p.product_id
    GROUP BY st.region, p.product_name
),
ranked_products AS (
    SELECT *,
           RANK() OVER (
               PARTITION BY region
               ORDER BY total_revenue DESC
           ) AS rank_no
    FROM product_sales
)
SELECT *
FROM ranked_products
WHERE rank_no <= 3;
```

### Explanation — broken down piece by piece

1. **CTE = Common Table Expression** = a temporary named query at the top of your main query. `WITH name AS (...)` creates one.
2. **First CTE `product_sales`:** sums revenue per (region, product) pair → 1 row per combination.
3. **Second CTE `ranked_products`:** adds a `rank_no` column.
4. `RANK() OVER (PARTITION BY region ORDER BY total_revenue DESC)` translates to:
   - "For each region separately, sort products by revenue DESC, and number them 1, 2, 3…"
5. **Final SELECT:** keep only rows where `rank_no <= 3` → top 3 per region.

### Expected output shape

| region | product_name | total_revenue | rank_no |
|---|---|---|---|
| North East | Standing Desk | ... | 1 |
| North East | Laptop Pro 15 | ... | 2 |
| North East | Office Chair Deluxe | ... | 3 |
| Midwest | ... | ... | 1 |
| Midwest | ... | ... | 2 |
| Midwest | ... | ... | 3 |
| West | ... | ... | 1 |
| West | ... | ... | 2 |
| West | ... | ... | 3 |

> If `RANK()` doesn't work in your SQL flavour, try `DENSE_RANK()` — same idea, slightly different tie-breaking.

---

## STEP 10 — Flag Stores with Declining Revenue (Question 3)

We want stores where revenue went **Jan > Feb > Mar** (strictly down).

### Step 10a — Build a monthly revenue CTE

```sql
WITH monthly_revenue AS (
    SELECT
        store_id,
        MONTH(STR_TO_DATE(sale_date, '%d-%m-%Y')) AS month_no,
        SUM(revenue) AS total_revenue
    FROM sales
    GROUP BY
        store_id,
        MONTH(STR_TO_DATE(sale_date, '%d-%m-%Y'))
)
SELECT * FROM monthly_revenue;
```

### Step 10b — Self-join 3 times for Jan / Feb / Mar

```sql
WITH monthly_revenue AS (
    SELECT
        store_id,
        MONTH(STR_TO_DATE(sale_date, '%d-%m-%Y')) AS month_no,
        SUM(revenue) AS total_revenue
    FROM sales
    GROUP BY store_id, MONTH(STR_TO_DATE(sale_date, '%d-%m-%Y'))
)
SELECT
    jan.store_id,
    jan.total_revenue AS january_revenue,
    feb.total_revenue AS february_revenue,
    mar.total_revenue AS march_revenue
FROM monthly_revenue jan
JOIN monthly_revenue feb ON jan.store_id = feb.store_id
JOIN monthly_revenue mar ON jan.store_id = mar.store_id
WHERE jan.month_no = 1
  AND feb.month_no = 2
  AND mar.month_no = 3
  AND jan.total_revenue > feb.total_revenue
  AND feb.total_revenue > mar.total_revenue;
```

### Explanation

- `STR_TO_DATE(sale_date, '%d-%m-%Y')` → converts the text date `04-03-2024` into a real date
- `MONTH(...)` → extracts the month number (1, 2, 3)
- We **join the same CTE to itself 3 times**, once per month, naming each instance `jan`, `feb`, `mar`
- The final `WHERE` keeps only rows where revenue strictly decreased: `jan > feb > mar`

### What you'll see
Probably **2–4 stores** that lost momentum through Q1. These are the ones the client urgently needs to investigate.

> If your sale_date has multiple formats (it does — Day 1 found `01/15/2024`, `Feb 8, 2024`, `2024.03.12`), some rows will fail `STR_TO_DATE` and become `NULL`. That's OK — they'll just be excluded. Day 5 will fix this properly.

---

## STEP 11 — Bonus Analytical Queries (Optional but Impressive)

### Revenue by category

```sql
SELECT
    p.category,
    SUM(s.revenue) AS total_revenue,
    ROUND(100.0 * SUM(s.revenue) / (SELECT SUM(revenue) FROM sales), 2) AS pct_of_total
FROM sales s
JOIN products p ON s.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;
```

### Average order value per region

```sql
SELECT
    st.region,
    COUNT(DISTINCT s.transaction_id) AS num_orders,
    ROUND(AVG(s.revenue), 2) AS avg_order_value
FROM sales s
JOIN stores st ON s.store_id = st.store_id
GROUP BY st.region;
```

### Best salesperson per region

```sql
WITH sp_sales AS (
    SELECT
        st.region,
        s.salesperson,
        SUM(s.revenue) AS rev
    FROM sales s
    JOIN stores st ON s.store_id = st.store_id
    GROUP BY st.region, s.salesperson
),
ranked AS (
    SELECT *, RANK() OVER (PARTITION BY region ORDER BY rev DESC) AS rk
    FROM sp_sales
)
SELECT * FROM ranked WHERE rk = 1;
```

### Explanation

- These show off the same **GROUP BY + RANK() + CTE** pattern from Step 9
- Once you've internalised that pattern, you can answer almost any "who's the best at X per Y" question

---

## STEP 12 — Export the Joined Table as CSV

You need `sales_joined.csv` for Day 3 (Python ingestion).

### In MySQL Workbench
1. Run `SELECT * FROM sales_joined;`
2. Above the result grid → click **Export Recordset to External File**
3. Save as `sales_joined.csv`

### In DB Browser for SQLite
`File → Export → Table(s) as CSV file` → pick `sales_joined` → save.

### Via SQL (universal)
```sql
SELECT * FROM sales_joined
INTO OUTFILE '/path/to/sales_joined.csv'
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n';
```
*(MySQL syntax; file path must be writeable by the MySQL server.)*

### Explanation
- Day 3 will read this file from raw Python with no Pandas
- A flat CSV is the universal handoff format between tools

---

## STEP 13 — Save Your Full SQL Script

1. Copy every query you wrote today into one file
2. Add comments above each section so future-you remembers what each block does:

```sql
-- =============================================
-- RetailCo Q1 Sales Audit — Day 2 SQL Script
-- Author: <your name>
-- Date:   2024-05-15
-- =============================================

-- 1. Setup
CREATE DATABASE RetailCo;
USE RetailCo;

-- 2. Verify imports
SELECT * FROM sales;
SELECT * FROM products;
SELECT * FROM stores;

-- 3. Master JOIN
-- ... (your join query)

-- 4. Materialise the join
CREATE TABLE sales_joined AS ...

-- 5. Total revenue per store
-- ... etc.
```

3. Save as `sqlquery.sql`

### Explanation
- A well-commented `.sql` file is your **paper trail** — exactly like the cleaning log on Day 5
- A teammate (or future you) should be able to open it and rerun the whole analysis in 60 seconds

---

## STEP 14 — Final Summary Output

Print or screenshot these 4 things to attach to your submission:

1. **Top 3 / Bottom 3 stores** (from Step 7)
2. **Top 3 products per region** (from Step 9)
3. **Declining stores** (from Step 10)
4. **A one-sentence headline insight** in plain English, e.g. *"LA Flagship leads Q1 at ~$42k while SF Downtown trails at ~$9k — a 4.4× gap inside the same region."*

### Explanation
- SQL output by itself is just numbers — your **insight sentence** is what makes it analyst-level work
- The client doesn't pay for queries, they pay for *interpretation*

---

## Recommended `.sql` Script Structure

1. Database setup (`CREATE DATABASE`, `USE`)
2. Sanity check imports (`SELECT *` × 3)
3. Master JOIN (sales + stores + products)
4. `CREATE TABLE sales_joined`
5. Total revenue per store
6. Region name standardisation (`UPDATE ... CASE`)
7. Top 3 products per region (CTE + RANK)
8. Declining-revenue stores (3-way self-join)
9. Bonus queries (category, AOV, top salesperson)
10. Comments and date stamps throughout

---

## Final Deliverables for Day 2

| File | Purpose |
|---|---|
| `day2/sqlquery.sql` | Full annotated SQL script |
| `day2/jointable.csv` (or `sales_joined.csv`) | Materialised joined dataset for Day 3 |
| `day2/revenue by store_id.csv` | Result of the per-store revenue query |
| `day2/Day 2 SQL Analysis.pdf` (optional) | Written interpretation of the results |

---

## Bonus — Common SQL Mistakes to Avoid

### ❌ Forgetting `GROUP BY`
```sql
SELECT region, SUM(revenue) FROM sales JOIN stores USING(store_id);  -- wrong
```
Will error or give one giant total. You **must** group by every non-aggregated column.

### ❌ Using `WHERE` instead of `HAVING` for aggregates
```sql
SELECT store_id, SUM(revenue) AS rev FROM sales
GROUP BY store_id
WHERE SUM(revenue) > 10000;  -- wrong
```
Correct → use `HAVING SUM(revenue) > 10000`. `WHERE` filters rows; `HAVING` filters groups.

### ❌ Joining without the join key
```sql
SELECT * FROM sales JOIN stores;  -- wrong — gives 281 × 12 = 3,372 rows!
```
Always specify `ON s.store_id = st.store_id`.

### ❌ Confusing `INNER JOIN` vs `LEFT JOIN`
- `INNER JOIN` drops rows with no match (e.g. sales with empty `store_id`)
- `LEFT JOIN` keeps all rows from the left table, fills nulls where no match
- For Day 2's analytical questions, **INNER JOIN is fine** because we want valid sales only

---

## Real Industry Tip

In real consulting:
- **SQL is the lingua franca.** Every analyst, every backend engineer, every data scientist speaks it.
- A good SQL query is **readable** — uppercase keywords (`SELECT`, `FROM`, `JOIN`), one column per line, indented JOIN conditions.
- **Always save your query.** Re-running > re-typing. Your `.sql` file is part of the deliverable.
- The CTE + window-function pattern from Step 9 will appear in **every** dashboard you ever build.

---

## What Day 2 Sets You Up For

| Day | What you'll reuse from Day 2 |
|---|---|
| Day 3 (raw Python) | `sales_joined.csv` is the input file |
| Day 4 (Pandas) | `pd.merge()` is exactly your SQL `JOIN` |
| Day 4 (Pandas) | `df.groupby().sum()` is your SQL `GROUP BY ... SUM()` |
| Day 4 (Pandas) | `df['rank'] = df['revenue'].rank()` is your SQL `RANK() OVER` |
| Day 7 (Power BI) | DAX measures like `TOTALYTD` mirror SQL aggregation logic |

> **The 3 patterns from today — JOIN, GROUP BY + aggregate, RANK + PARTITION BY — power 90% of all reporting work you'll ever do.**
