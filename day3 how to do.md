# Day 3 — Python Ingestion (No Pandas) Step-by-Step

**Goal:** Build a Python script that reads the 3 raw CSV files, merges them into one combined table, and exports `combined_sales.csv` — **without using Pandas.**

You must deliver:

1. `ingest.py` (or `ingest.ipynb`) — the script
2. `combined_sales.csv` — the merged output
3. A console summary printed at the end of the run

> **Why no Pandas today?** Because tomorrow (Day 4) when you write `pd.merge(sales, products)` in one line, you'll *understand* what it's doing under the hood. Today is the "do it manually so Pandas feels like magic" day.

---

## STEP 1 — Set Up the Project Structure

Your folder should look like this before you start:

```
Day3/
├── ingest.py            ← you will write this
├── dataset/             ← copy the 3 raw CSVs here, OR reference them by relative path
│   ├── sales.csv
│   ├── products.csv
│   └── stores.csv
└── combined_sales.csv   ← will be created by your script
```

### Explanation
- Keep your raw input files and your script in **predictable locations**
- Use **relative paths** in your code (`dataset/sales.csv`) instead of absolute paths (`C:\Users\...`) so the script works on any computer

---

## STEP 2 — Import Required Libraries

```python
import csv
from pathlib import Path
from datetime import datetime
```

### Explanation
- `csv` → Python's built-in CSV reader/writer (no install needed)
- `pathlib.Path` → modern, OS-safe way to handle file paths (works on Windows + Mac + Linux)
- `datetime` → for parsing and validating dates

**No pandas. No numpy. Just the standard library.**

---

## STEP 3 — Define File Paths

```python
DATA_DIR = Path("dataset")

SALES_FILE    = DATA_DIR / "sales.csv"
PRODUCTS_FILE = DATA_DIR / "products.csv"
STORES_FILE   = DATA_DIR / "stores.csv"
OUTPUT_FILE   = Path("combined_sales.csv")
```

### Explanation
- Declaring paths at the top makes them easy to change later
- `Path("dataset") / "sales.csv"` is the modern way to join paths — it picks `/` or `\` automatically based on your OS

---

## STEP 4 — Write a Reusable `load_csv()` Function

```python
def load_csv(file_path):
    """Read a CSV file and return a list of dictionaries (one per row)."""
    with open(file_path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)
```

### Explanation
- `csv.DictReader` turns each row into a dictionary like:
  ```python
  {"transaction_id": "TXN1001", "store_id": "S01", "revenue": "224.95", ...}
  ```
- `with open(...) as f:` automatically closes the file when done — even if an error happens
- `encoding="utf-8"` is the safe default for CSVs
- `newline=""` prevents weird blank-line issues on Windows

---

## STEP 5 — Load All 3 Files

```python
sales    = load_csv(SALES_FILE)
products = load_csv(PRODUCTS_FILE)
stores   = load_csv(STORES_FILE)

print(f"Loaded {len(sales)} sales rows")
print(f"Loaded {len(products)} products rows")
print(f"Loaded {len(stores)} stores rows")
```

### Expected output

```
Loaded 281 sales rows
Loaded 15 products rows
Loaded 12 stores rows
```

### Explanation
- `len(list)` gives the number of rows
- These print statements are your **first validation check** — if any number looks wrong, the import failed

---

## STEP 6 — Build Lookup Dictionaries for Fast Joining

Instead of looping through `products` and `stores` again and again, we build **lookup dictionaries** keyed by ID:

```python
product_lookup = {row["product_id"]: row for row in products}
store_lookup   = {row["store_id"]:   row for row in stores}
```

### Explanation
- This is called a **dict comprehension** — it builds a dictionary in one line
- After this, `product_lookup["P001"]` instantly returns the full product row
- Dictionary lookup is **O(1)** — basically free — much faster than searching the list each time
- This is exactly what SQL does internally when you write a JOIN, and what Pandas does on `pd.merge`

---

## STEP 7 — Merge with Error Handling

Now combine each sale with its matching product and store info, wrapped in `try/except`:

```python
combined = []
skipped  = []

for row in sales:
    try:
        product = product_lookup.get(row["product_id"])
        store   = store_lookup.get(row["store_id"])

        if product is None or store is None:
            skipped.append({
                "transaction_id": row.get("transaction_id"),
                "reason": "missing product_id" if product is None else "missing store_id"
            })
            continue

        merged_row = {
            # sale columns
            "transaction_id": row["transaction_id"],
            "sale_date":      row["sale_date"],
            "store_id":       row["store_id"],
            "product_id":     row["product_id"],
            "quantity":       row["quantity"],
            "unit_price":     row["unit_price"],
            "discount_pct":   row["discount_pct"],
            "revenue":        row["revenue"],
            "salesperson":    row.get("salesperson", ""),

            # store columns
            "store_name": store["store_name"],
            "city":       store["city"],
            "region":     store["region"],
            "manager":    store["manager"],

            # product columns
            "product_name": product["product_name"],
            "category":     product["category"],
            "subcategory":  product["subcategory"],
            "unit_cost":    product["unit_cost"],
            "supplier":     product["supplier"],
        }
        combined.append(merged_row)

    except Exception as e:
        skipped.append({
            "transaction_id": row.get("transaction_id", "?"),
            "reason": f"unexpected error: {e}"
        })

print(f"\nMerged rows:  {len(combined)}")
print(f"Skipped rows: {len(skipped)}")
```

### Explanation

- `product_lookup.get(key)` returns `None` if the key isn't found (instead of crashing with `KeyError`)
- `if product is None or store is None:` → if either lookup failed, we **skip the row and remember why**
- `try/except` catches *any other* unexpected error (bad data type, missing column) and logs it instead of letting the script crash
- The `skipped` list is your **error log** — exactly like a real data pipeline would have

> The brief explicitly says: *"Add error handling (try/except) so the script doesn't crash on bad rows."* This step does that.

---

## STEP 8 — Validation: Unique Store IDs, Date Range, Etc.

```python
unique_stores   = {row["store_id"] for row in combined}
unique_products = {row["product_id"] for row in combined}
unique_regions  = {row["region"]    for row in combined}

dates = []
for row in combined:
    raw_date = row["sale_date"]
    if not raw_date:
        continue
    # try a few common formats — the raw data is messy
    for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%m/%d/%Y", "%Y.%m.%d", "%b %d, %Y"):
        try:
            dates.append(datetime.strptime(raw_date, fmt))
            break
        except ValueError:
            continue

print(f"\nUnique store IDs:   {len(unique_stores)}  →  {sorted(unique_stores)}")
print(f"Unique product IDs: {len(unique_products)}")
print(f"Unique regions:     {sorted(unique_regions)}")
if dates:
    print(f"Date range:         {min(dates).date()}  →  {max(dates).date()}")
```

### Explanation

- `{row["store_id"] for row in combined}` is a **set comprehension** — it builds a set of unique values in one line
- Sets automatically remove duplicates (perfect for "how many unique stores?")
- The date parser **tries multiple formats** because the raw data has dates like `01/15/2024`, `Feb 8, 2024`, `2024.03.12` — we discovered this on Day 1
- `min()` and `max()` give the earliest and latest sale date

### Expected output

```
Unique store IDs:   12  →  ['S01', 'S02', ..., 'S12']
Unique product IDs: 15
Unique regions:     ['Midwest', 'NorthEast', 'North East', 'West', 'mid west', 'north east']
Date range:         2024-01-01  →  2024-03-28
```

> Notice the unique regions list shows 6 values for what should be 3 — that's the **region casing issue** showing up again. Day 5 will fix it.

---

## STEP 9 — Write the Combined Data to CSV

```python
if combined:
    fieldnames = list(combined[0].keys())

    with open(OUTPUT_FILE, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(combined)

    print(f"\nWrote {len(combined)} rows to {OUTPUT_FILE}")
```

### Explanation

- `csv.DictWriter` is the writer counterpart to `DictReader`
- `fieldnames` tells the writer the column order (taken from the first merged row's keys)
- `writeheader()` writes the column headers row
- `writerows()` writes all the data rows in one call
- The output file `combined_sales.csv` is what Day 4 will load into Pandas

---

## STEP 10 — Print the Final Summary Report

```python
print("\n" + "=" * 50)
print("  INGEST SUMMARY")
print("=" * 50)
print(f"Sales rows read:     {len(sales)}")
print(f"Products rows read:  {len(products)}")
print(f"Stores rows read:    {len(stores)}")
print(f"Merged rows written: {len(combined)}")
print(f"Skipped rows:        {len(skipped)}")

if skipped:
    print("\nSkipped detail (first 5):")
    for s in skipped[:5]:
        print(f"  - {s['transaction_id']}: {s['reason']}")

print(f"\nOutput file: {OUTPUT_FILE.resolve()}")
print("=" * 50)
print("Done ✔")
```

### Explanation

- A **final summary** is what makes the script feel professional
- The visual `===` separator makes the summary easy to spot in a long console log
- Printing the **first 5 skipped rows** helps you debug without flooding the terminal
- `OUTPUT_FILE.resolve()` prints the full absolute path so you know exactly where the file is

---

## STEP 11 — Run It & Check the Output

```bash
python ingest.py
```

You should see the full validation output, summary block, and a freshly created `combined_sales.csv`.

Open `combined_sales.csv` in Excel or any text editor and verify:

- ✔ It has roughly **278–280 rows** (some skipped due to missing store_id)
- ✔ Each row has merged sale + store + product columns
- ✔ No crashes

### Explanation

- Running the script end-to-end is the only real test
- If it crashes, the error message + your `skipped` list tell you exactly what broke

---

## STEP 12 — Save as `.ipynb` if Required

The brief asks for `ingest.py` but the existing project shows `ingest.ipynb`. Both work.

### Convert script → notebook
1. Open Jupyter Lab or VS Code
2. New notebook → paste each STEP into a separate cell
3. Add **markdown cells** above each code cell explaining what it does (same as the steps in this guide)
4. Run all cells top to bottom
5. Save as `ingest.ipynb`

### Explanation
- A `.ipynb` is just a script with inline documentation + saved output
- For internship submissions, notebooks look more polished because the markers can see your output without running the code

---

## Complete `ingest.py` (Putting It All Together)

```python
"""
RetailCo Q1 Sales Audit — Day 3 Ingestion Script
Reads raw CSVs, merges them, validates, and exports combined_sales.csv.
No Pandas — built-in Python only.
"""

import csv
from pathlib import Path
from datetime import datetime

# --- paths ---
DATA_DIR      = Path("dataset")
SALES_FILE    = DATA_DIR / "sales.csv"
PRODUCTS_FILE = DATA_DIR / "products.csv"
STORES_FILE   = DATA_DIR / "stores.csv"
OUTPUT_FILE   = Path("combined_sales.csv")


def load_csv(file_path):
    with open(file_path, mode="r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    # 1. Load
    sales    = load_csv(SALES_FILE)
    products = load_csv(PRODUCTS_FILE)
    stores   = load_csv(STORES_FILE)
    print(f"Loaded {len(sales)} sales, {len(products)} products, {len(stores)} stores")

    # 2. Lookups
    product_lookup = {p["product_id"]: p for p in products}
    store_lookup   = {s["store_id"]:   s for s in stores}

    # 3. Merge with error handling
    combined, skipped = [], []
    for row in sales:
        try:
            product = product_lookup.get(row["product_id"])
            store   = store_lookup.get(row["store_id"])
            if product is None or store is None:
                skipped.append({"transaction_id": row.get("transaction_id"),
                                "reason": "missing product_id" if product is None else "missing store_id"})
                continue
            combined.append({
                "transaction_id": row["transaction_id"],
                "sale_date":      row["sale_date"],
                "store_id":       row["store_id"],
                "product_id":     row["product_id"],
                "quantity":       row["quantity"],
                "unit_price":     row["unit_price"],
                "discount_pct":   row["discount_pct"],
                "revenue":        row["revenue"],
                "salesperson":    row.get("salesperson", ""),
                "store_name":     store["store_name"],
                "city":           store["city"],
                "region":         store["region"],
                "manager":        store["manager"],
                "product_name":   product["product_name"],
                "category":       product["category"],
                "subcategory":    product["subcategory"],
                "unit_cost":      product["unit_cost"],
                "supplier":       product["supplier"],
            })
        except Exception as e:
            skipped.append({"transaction_id": row.get("transaction_id", "?"),
                            "reason": f"unexpected error: {e}"})

    # 4. Validation
    unique_stores  = {r["store_id"] for r in combined}
    unique_regions = {r["region"]   for r in combined}
    dates = []
    for r in combined:
        raw = r["sale_date"]
        if not raw: continue
        for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%m/%d/%Y", "%Y.%m.%d", "%b %d, %Y"):
            try:
                dates.append(datetime.strptime(raw, fmt))
                break
            except ValueError:
                continue

    print(f"Unique stores:  {len(unique_stores)}")
    print(f"Unique regions: {sorted(unique_regions)}")
    if dates:
        print(f"Date range:     {min(dates).date()} → {max(dates).date()}")

    # 5. Write output
    if combined:
        with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(combined[0].keys()))
            w.writeheader()
            w.writerows(combined)

    # 6. Summary
    print("\n" + "=" * 50)
    print("  INGEST SUMMARY")
    print("=" * 50)
    print(f"Sales rows read:     {len(sales)}")
    print(f"Merged rows written: {len(combined)}")
    print(f"Skipped rows:        {len(skipped)}")
    if skipped:
        print("First 5 skipped:")
        for s in skipped[:5]:
            print(f"  - {s['transaction_id']}: {s['reason']}")
    print(f"\nOutput file: {OUTPUT_FILE.resolve()}")
    print("Done ✔")


if __name__ == "__main__":
    main()
```

### Explanation
- Wrapping the logic in `def main():` and `if __name__ == "__main__":` is the standard Python idiom
- It means the script can be imported by another file *without* running the main code automatically
- That's a small habit that signals **professional code**

---

## Recommended Script Structure

1. Imports
2. File-path constants
3. Helper function (`load_csv`)
4. Load all 3 files
5. Build lookup dicts
6. Merge with try/except + skipped log
7. Validate (unique counts, date range)
8. Write `combined_sales.csv`
9. Print summary
10. `if __name__ == "__main__":` entry point

---

## Final Deliverables for Day 3

| File | Purpose |
|---|---|
| `Day3/ingest.py` (or `ingest.ipynb`) | The script |
| `Day3/combined_sales.csv` | Merged dataset for Day 4 |
| Console summary | Proof the script ran clean |

---

## Bonus — Useful Extensions

### Bonus 1: Save skipped rows for auditing
```python
if skipped:
    with open("skipped_rows.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["transaction_id", "reason"])
        w.writeheader()
        w.writerows(skipped)
```

### Bonus 2: Calculate revenue ourselves and compare
```python
for r in combined:
    try:
        qty   = float(r["quantity"])
        price = float(r["unit_price"])
        disc  = float(r["discount_pct"] or 0)
        expected = round(qty * price * (1 - disc/100), 2)
        actual   = float(r["revenue"])
        r["revenue_check"] = "OK" if abs(expected - actual) < 0.5 else "MISMATCH"
    except (ValueError, TypeError):
        r["revenue_check"] = "INVALID"
```

### Bonus 3: Top 5 stores by revenue (without Pandas!)
```python
store_totals = {}
for r in combined:
    try:
        store_totals[r["store_name"]] = store_totals.get(r["store_name"], 0) + float(r["revenue"])
    except ValueError:
        continue

top5 = sorted(store_totals.items(), key=lambda x: x[1], reverse=True)[:5]
print("Top 5 stores by revenue:")
for name, rev in top5:
    print(f"  {name:<25} ${rev:,.2f}")
```

---

## Common Day 3 Mistakes to Avoid

### ❌ Forgetting `newline=""` on `open()`
On Windows this produces blank rows between every line. Always:
```python
open(path, "r", encoding="utf-8", newline="")   # right
```

### ❌ Using `row["product_id"]` without checking
If the key is missing it throws `KeyError`. Safer:
```python
row.get("product_id")   # returns None instead of crashing
```

### ❌ Skipping the try/except
The brief explicitly requires it. Even one bad row will crash the whole script otherwise.

### ❌ Reusing the same variable name (`row`)
Inside nested loops you can accidentally overwrite the outer `row`. Use distinct names like `sale_row`, `product`, `store`.

### ❌ Using Pandas "just to peek"
The whole point of Day 3 is to **not** use Pandas. Even `import pandas` defeats the exercise.

---

## Real Industry Tip

In real companies:
- **Data ingestion scripts are everywhere.** Every dashboard, every report, every ML model starts with one.
- They are usually written in raw Python or in Airflow/dbt — not in notebooks
- The `skipped` list pattern (log the failure, keep processing) is exactly how production pipelines handle bad data
- A pipeline that **silently swallows errors** is dangerous. Always log them.

That's why your Day 3 script will *feel* like real production code — because it mostly is.

---

## What Day 3 Sets You Up For

| Day | What you'll reuse from Day 3 |
|---|---|
| Day 4 (Pandas) | `combined_sales.csv` is the input file |
| Day 4 (Pandas) | You'll see `pd.merge()` does in 1 line what Step 7 did in 30 lines — that's the "magic" moment |
| Day 5 (Cleaning) | The `skipped` rows you logged are real cleaning candidates |
| Day 7 (Power BI) | The same merge logic appears as **relationships** in the data model |

> **By writing the merge yourself today, you understand what every BI tool does internally. That's the whole point.**
