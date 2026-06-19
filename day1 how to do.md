# Day 1 — Excel First Look (Step-by-Step)

**Goal:** Open the 3 raw CSV files in Excel and create:

1. `RetailCo.xlsx` — annotated workbook
2. A **PivotTable** showing revenue by region and category
3. **Conditional formatting** highlighting top and bottom 3 stores
4. A **bar chart** of revenue by region
5. A "weird stuff" list of every data problem you notice (you'll fix it on Day 5)

This is the *first look*. You are NOT cleaning anything today — just exploring and noting issues.

---

## STEP 1 — Open All Three CSV Files in Excel

1. Open Excel
2. `File → Open` → browse to the `dataset/` folder
3. Open these one by one:
   - `sales.csv`
   - `products.csv`
   - `stores.csv`

### Explanation

- A `.csv` file is just plain text with values separated by commas
- Excel opens it as a normal sheet
- We open all three because the data is **split across files** — sales doesn't know the store name, products doesn't know who sold it, etc.

---

## STEP 2 — Save Everything as One Workbook

1. Click `File → Save As`
2. Save as: `RetailCo.xlsx` (Excel Workbook format, NOT `.csv`)
3. Then copy each CSV's data into its own sheet inside this workbook:
   - Sheet 1 → `sales`
   - Sheet 2 → `products`
   - Sheet 3 → `stores`

### Explanation

- We save as `.xlsx` because:
  - `.csv` cannot store PivotTables, charts, or formatting
  - We need one file to hold *all* our work
- Each table gets its own sheet so we can reference them cleanly

---

## STEP 3 — Explore the Structure

For **each sheet**, write down at the top in row 1:

| Question | sales | products | stores |
|---|---|---|---|
| Number of rows? | 281 (+1 duplicate) | 15 | 12 |
| Number of columns? | 10 | 7 | 7 |
| What is the key column? | `transaction_id` | `product_id` | `store_id` |
| Any oddities? | many — see Step 9 | category casing, P013 dup | region casing, negative phones |

### Explanation

- **Rows count** → tells you the data size
- **Columns** → tells you what you have to work with
- **Key column** → the column you'll use to JOIN tables (like `store_id` links `sales` to `stores`)
- This 5-minute structural check saves you hours later

---

## STEP 4 — Format the Data as Excel Tables

For each sheet:

1. Click any cell in the data
2. Press `Ctrl + T` (or `Insert → Table`)
3. Tick **"My table has headers"**
4. Click OK
5. In the **Table Design** ribbon, rename them:
   - Sales table → `tblSales`
   - Products table → `tblProducts`
   - Stores table → `tblStores`

### Explanation

- A **Table** is smarter than a plain range:
  - Auto-extends when you add new rows
  - You can refer to columns by name (e.g. `tblSales[revenue]`) instead of `B2:B282`
  - Makes XLOOKUP and PivotTables much easier
- Naming them makes formulas readable

---

## STEP 5 — Use XLOOKUP to Add Store Name into Sales

Go to the `sales` sheet. In the first empty column (right side of the table), add a header called `store_name_lookup`.

In the first data row of that column, type:

```excel
=XLOOKUP([@store_id], tblStores[store_id], tblStores[store_name], "MISSING")
```

Press Enter. Excel will auto-fill the formula down the whole table.

### Explanation

- `[@store_id]` → "the value in this row's `store_id` column"
- `tblStores[store_id]` → the column we are searching IN
- `tblStores[store_name]` → the column we want the answer FROM
- `"MISSING"` → what to show if no match found (safer than `#N/A`)

**Why XLOOKUP and not VLOOKUP?**
- VLOOKUP only looks LEFT-to-RIGHT, breaks if columns are reordered
- XLOOKUP has built-in "if not found" handling
- XLOOKUP is the modern Excel best practice

You will see most rows fill with the correct name like "LA Flagship", but rows where `store_id` is empty will show "MISSING" — **that's a data quality issue you just discovered.** Note it down.

---

## STEP 6 — Add a Calculated `revenue_check` Column (Optional but Smart)

In the `sales` sheet, add another column called `revenue_check`:

```excel
=[@quantity] * [@unit_price] * (1 - [@discount_pct]/100)
```

Then in the next column add:

```excel
=IF(ROUND([@revenue],2)=ROUND([@revenue_check],2), "OK", "MISMATCH")
```

### Explanation

- This recomputes revenue from `quantity × unit_price × (1 − discount%)` and compares to the file's `revenue` value
- Any row showing **MISMATCH** is suspicious → maybe the revenue cell is wrong (e.g. `"N/A"`, blank, or a typo)
- This trick instantly surfaces ~3–4 problem rows you'd miss by eye

---

## STEP 7 — Build the PivotTable (Revenue by Region & Category)

1. Click any cell inside `tblSales`
2. `Insert → PivotTable`
3. **Place it on a new sheet** called `Pivot`
4. In the **PivotTable Fields** panel on the right, drag:
   - `region` → **Rows**
   - `category` → **Columns**
   - `revenue` → **Values** (it will say "Sum of revenue" — that's what we want)

### Wait — `region` and `category` aren't in `tblSales`!

Right. `region` lives in `tblStores`, `category` lives in `tblProducts`. Two options:

**Option A (easier for Day 1):** Add helper columns to `tblSales` using XLOOKUP, same way you added `store_name_lookup`:

```excel
region    = XLOOKUP([@store_id],   tblStores[store_id],   tblStores[region],   "MISSING")
category  = XLOOKUP([@product_id], tblProducts[product_id], tblProducts[category], "MISSING")
```

Now `region` and `category` are available to drag into the PivotTable.

**Option B (advanced):** Use Power Pivot → Data Model → relationships. Skip this on Day 1.

### Explanation

- A **PivotTable** is Excel's summary tool. It groups + aggregates with no formulas.
- `Rows = region` + `Columns = category` + `Values = Sum(revenue)` → gives you a grid: each cell = total revenue for that region × category combination.
- This **one PivotTable answers the client's headline question:** "Where is revenue uneven?"

---

## STEP 8 — Apply Conditional Formatting (Top & Bottom 3 Stores)

1. Make a small helper PivotTable below the first one:
   - Rows → `store_name_lookup`
   - Values → `Sum of revenue`
   - Sort it descending by revenue
2. Select just the revenue values column
3. `Home → Conditional Formatting → Top/Bottom Rules → Top 10 Items…`
4. Change **10** to **3**, pick a **green fill** → OK
5. Do the same again: `Bottom 10 Items…` → change to **3**, pick **red fill**

### Explanation

- **Conditional formatting** colours cells based on rules
- Green for top 3 stores, red for bottom 3 stores → makes performers vs. laggards visible in 1 second
- The CEO doesn't read numbers — they read colours

What you'll see:
- Top 3 (green): **LA Flagship (~$42k), Downtown Flagship (~$33k), Midtown Outpost (~$31k)**
- Bottom 3 (red): **SF Downtown (~$9k), Brooklyn Hub (~$9k), Minneapolis Hub (~$17k)**

---

## STEP 9 — Create a Bar Chart of Revenue by Region

1. Make a *third* small PivotTable:
   - Rows → `region`
   - Values → `Sum of revenue`
2. Click any cell in it
3. `Insert → Recommended Charts → Clustered Bar`
4. Click OK

### Polish the chart

- Click the chart title → rename to: **"Q1 2024 Revenue by Region"**
- Right-click the chart → `Add Chart Element → Axis Titles` → label X = `Revenue ($)`, Y = `Region`
- Delete the legend (only 1 data series — no legend needed)
- Remove gridlines if cluttered

### Explanation

- A **bar chart** is the right pick for *category comparison* (regions are categories)
- We use a *horizontal* bar so region names are readable (no rotated labels)
- No 3D, no shadows, no chart-junk — clean and stakeholder-ready

---

## STEP 10 — Make Your "Weird Stuff" List

Create a new sheet called `Issues_Log`. Add these columns:

| File | Row / ID | What's weird | Action for Day 5 |
|---|---|---|---|
| stores | S02, S03, S09 | Region spelled `NorthEast`, `north east`, `mid west` | Standardise |
| stores | S07 | Phone is empty | Flag |
| stores | all rows | Phone numbers all negative (e.g. -867) | Flag — invalid data |
| products | P002, P009 | `electronics` (lowercase) | Title-case it |
| products | P013 | Identical to P001 (Laptop Pro 15) | Drop duplicate |
| products | P009 | `unit_cost` is empty | Fill or flag |
| sales | row 6 | Date as `01/15/2024` | Standardise format |
| sales | row 23 | Date as `Feb 8, 2024` | Standardise format |
| sales | row 68 | Date as `2024.03.12` | Standardise format |
| sales | rows 11, 89 | Empty `store_id` | Drop or flag |
| sales | row 34 | Empty `quantity` | Drop or recompute |
| sales | row 46 | `revenue = "N/A"` (text) | Recompute |
| sales | row 78 | `discount_pct = -5` | Reset to 0 |
| sales | row 121 | `quantity = 100` on a whiteboard (probably typo) | Flag |
| sales | row 156 | Empty `revenue` | Recompute |
| sales | last row | TXN1001 appears twice | Remove duplicate |
| sales | column `store_name` | Mostly `#N/A` | Drop the column |

### Explanation

- **You do not fix these on Day 1.** You only *find and document* them
- This list becomes the foundation of your `data_cleaning_log.xlsx` on Day 5
- The brief specifically said: *"Note down every weird thing you spot — you'll fix them properly on Friday."*

---

## STEP 11 — Add a Summary Sheet (Optional but Impressive)

Create a sheet called `Summary` with:

- **Total revenue** for Q1: `=SUM(tblSales[revenue])`
- **Total transactions:** `=COUNTA(tblSales[transaction_id])`
- **Average order value:** `=AVERAGE(tblSales[revenue])`
- **Number of stores:** `=COUNTA(tblStores[store_id])`
- **Number of products:** `=COUNTA(tblProducts[product_id])`
- A short paragraph in plain English: *"Q1 2024 revenue totalled approximately $X across 12 stores and 3 regions. West region's LA Flagship led; SF Downtown trailed."*

### Explanation

- This is the first thing anyone opens
- It anchors the rest of the workbook in business numbers, not Excel mechanics

---

## STEP 12 — Save and Clean Up

1. `Ctrl + S` to save
2. Make sure your sheets are in this order, left to right:
   - `Summary` → `Pivot` → `Issues_Log` → `sales` → `products` → `stores`
3. Colour the tabs:
   - Green = the polished deliverables (Summary, Pivot)
   - Yellow = working notes (Issues_Log)
   - Grey = raw data (sales, products, stores)

### Explanation

- Tab order = reading order. The first tab a stakeholder sees should be the **summary**, not raw data.
- Tab colours act like signposts.

---

## Recommended Workbook Structure

1. Open all 3 CSVs
2. Save as `.xlsx`
3. Format each as a named Excel Table
4. Add XLOOKUP helper columns (`store_name`, `region`, `category`)
5. Add `revenue_check` validation column
6. Build PivotTable: revenue by region × category
7. Build helper pivot + conditional formatting for top/bottom 3 stores
8. Build region bar chart
9. Fill the `Issues_Log` sheet
10. Add `Summary` sheet
11. Save final `RetailCo.xlsx`

---

## Final Deliverables for Day 1

| File | What's in it |
|---|---|
| `Day 1 Excel task/RetailCo.xlsx` | Workbook with 6 sheets (Summary, Pivot, Issues_Log, sales, products, stores), PivotTable, conditional formatting, bar chart |
| `Day 1 Excel task/pivot_table.pdf` | Optional — print the PivotTable as PDF for sharing |
| `Day 1 Excel task/day 1 task.pdf` | Optional — print the whole workbook for hand-in |

---

## Bonus — Quick Excel Tricks That Save Time

### See unique values quickly
Select a column → `Data → Remove Duplicates` (preview only, don't apply!) → tells you how many unique values exist.

### Find blanks in seconds
Select the column → `Ctrl + G` → click **Special** → tick **Blanks** → OK. Excel highlights every empty cell.

### Sort by multiple columns
`Data → Sort` → Add Level → e.g. sort by `region` ascending, then `revenue` descending.

### Freeze the header row
`View → Freeze Panes → Freeze Top Row` so the header stays visible when scrolling.

---

## Real Industry Tip

In real consulting work:
- **Excel is often the first step**, even when the final deliverable is Power BI
- Clients send messy CSVs and expect you to figure out the structure
- The `Issues_Log` you create today is what proves you actually *looked* at the data
- A senior analyst doesn't ask "what does the data look like?" — they ask **"what's wrong with it?"**

That's why Day 1's most important output isn't the chart — it's the `Issues_Log` sheet.

---

## What Day 1 Sets You Up For

| Day | What you'll reuse from Day 1 |
|---|---|
| Day 2 (SQL) | The same JOIN logic — XLOOKUP today = JOIN tomorrow |
| Day 3 (Python) | The same merge — `dict` lookups manually = same as XLOOKUP |
| Day 4 (Pandas) | The same pivot — `groupby().sum()` = Excel PivotTable |
| Day 5 (Cleaning) | Your `Issues_Log` becomes the cleaning plan |
| Day 6 (Charts) | Your bar chart becomes a Matplotlib version |
| Day 7 (Power BI) | Same PivotTable logic in DAX |

> **One dataset. One story. Six tools. Day 1 is where the story begins.**
