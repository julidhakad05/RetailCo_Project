# Day 7 — Power BI Executive Dashboard (Step-by-Step)

**Goal:** Build the **final client deliverable** — a 1-page Power BI dashboard a CEO can read in 5 minutes.

You must deliver:

1. `RetailCo_Dashboard.pbix` — the Power BI file
2. KPI cards: **Total Revenue · Total Orders · Average Order Value**
3. A **revenue by region** bar chart with drill-through to store level
4. A **monthly revenue trend** line chart
5. **One DAX measure:** `YTD Revenue = TOTALYTD(SUM(sales[revenue]), dates[date])`
6. **Slicers** for Category and Region
7. A clean, professional 1-page layout

> **The Day 7 mindset:** This is the *only artefact the client will actually use*. Charts, notebooks, SQL scripts — none of that gets opened. This file does. Treat it accordingly.

---

## STEP 1 — Install Power BI Desktop

If not installed:
1. Go to **Microsoft Store** on Windows → search "Power BI Desktop" → Install (free)
2. Or download from `powerbi.microsoft.com/desktop`
3. Open Power BI Desktop

### Explanation
- **Power BI Desktop** = the authoring tool. It's free on Windows.
- The `.pbix` file is the equivalent of a `.xlsx` — it stores data + visuals + measures in one file
- The client doesn't need Power BI to *view* it (they can use the free reader or Power BI Service)

---

## STEP 2 — Import `clean_sales.csv`

1. Click **Home → Get Data → Text/CSV**
2. Browse to `Day 5/clean_sales.csv` (the cleaned file from Day 5 — **never use the raw data**)
3. Click **Load** (NOT "Transform Data" yet — we just want it in first)

### Explanation
- Always import the **cleaned** dataset, not raw CSVs — otherwise all the Day 5 work was wasted
- The "Load" button skips Power Query for now; "Transform Data" opens the editor where you'd do more cleaning

---

## STEP 3 — Also Import `products.csv` and `stores.csv` as Dimension Tables

Repeat Step 2 for:
- `dataset/products.csv` (cleaned version if you have one)
- `dataset/stores.csv` (with the region names already standardised)

You should now see 3 tables in the **Data pane** on the right:
- `clean_sales` (your fact table)
- `products` (dimension)
- `stores` (dimension)

### Explanation
- This is the **star schema** from Day 2 — fact table in the middle, dimensions around it
- Having dimensions as separate tables lets us **slice** by category or region cleanly
- If your `clean_sales.csv` already has all the joined columns, you can technically skip this step — but a proper model is more flexible

---

## STEP 4 — Create a Date Table (Critical for DAX Time Intelligence)

In the **Modeling** tab → **New Table** → paste:

```DAX
dim_date =
ADDCOLUMNS (
    CALENDAR ( DATE(2024,1,1), DATE(2024,3,31) ),
    "Year",       YEAR([Date]),
    "Month",      MONTH([Date]),
    "MonthName",  FORMAT([Date], "MMM"),
    "Quarter",    "Q" & QUARTER([Date])
)
```

Then mark it as a date table:
1. Click `dim_date` in the Data pane
2. Right-click → **Mark as date table** → pick the `Date` column

### Explanation
- Power BI's **time intelligence functions** (like `TOTALYTD`, `SAMEPERIODLASTYEAR`, etc.) need a proper date table
- A "proper" date table has **every single day** in the period — not just the dates you have sales for
- Without this, `TOTALYTD` will return blank — a classic intern trap

---

## STEP 5 — Build the Data Model (Relationships)

Switch to **Model view** (the diagram icon on the left).

Drag-create these relationships:

| From | To | Cardinality | Cross filter |
|---|---|---|---|
| `clean_sales[store_id]` | `stores[store_id]` | Many-to-One | Single |
| `clean_sales[product_id]` | `products[product_id]` | Many-to-One | Single |
| `clean_sales[sale_date]` | `dim_date[Date]` | Many-to-One | Single |

### Explanation

- **Many-to-One** because:
  - Many sales transactions ↔ one store (each sale belongs to exactly one store)
  - Many sales transactions ↔ one product
  - Many sales transactions ↔ one date
- **Single direction** filtering = filters flow from dimensions DOWN to the fact table (the safe default)
- Avoid **bi-directional** relationships unless you really need them — they create silent calculation errors

Your model should look like a 4-table star with `clean_sales` in the centre.

---

## STEP 6 — Write the Core DAX Measures

Right-click on `clean_sales` in the Data pane → **New measure**. Paste these one at a time:

### Measure 1: Total Revenue
```DAX
Total Revenue = SUM(clean_sales[revenue])
```

### Measure 2: Total Orders
```DAX
Total Orders = DISTINCTCOUNT(clean_sales[transaction_id])
```

### Measure 3: Average Order Value (AOV)
```DAX
AOV = DIVIDE([Total Revenue], [Total Orders])
```

### Measure 4: YTD Revenue (the one the brief requires)
```DAX
YTD Revenue = TOTALYTD( SUM(clean_sales[revenue]), dim_date[Date] )
```

### Measure 5 (bonus): Gross Margin %
```DAX
Gross Margin % =
DIVIDE(
    SUMX(clean_sales, clean_sales[revenue] - (clean_sales[quantity] * RELATED(products[unit_cost]))),
    [Total Revenue]
)
```

### Explanation

- **Measures vs columns:** measures are formulas that recalculate on demand based on filters. Columns are computed once and stored. Always **prefer measures** for aggregations.
- `DIVIDE(a, b)` is safer than `a / b` — it returns blank instead of erroring on divide-by-zero
- `DISTINCTCOUNT` is the right way to count orders — `COUNT` would over-count if a transaction has multiple line items
- `TOTALYTD(...)` is the *exact* DAX measure the brief asks for
- `RELATED()` follows the relationship to grab a column from the connected dimension table

> **Format the measures:** Click each measure → in the ribbon, set **Format = Currency ($)** for revenue/AOV, **Whole Number** for orders, **Percentage** for margin.

---

## STEP 7 — Build the KPI Cards (Top Row)

1. Click in the empty canvas
2. From the **Visualizations** pane, click the **Card** visual (a single number)
3. Drag `Total Revenue` measure into the **Fields** well
4. Position the card in the **top-left**
5. Repeat for `Total Orders` (middle) and `AOV` (right)

### Polish each card

- Title → "Total Revenue" / "Orders" / "Avg Order Value"
- Background → white or light grey
- Border → subtle drop shadow (Format → Effects → Shadow)
- Font size for the big number → 36pt+ (bold)
- All 3 cards same height → align via the **Format → Size & Position** menu

### Explanation
- KPI cards = the **headline numbers** the CEO sees first
- 3 cards in a row at the top is the universal dashboard pattern
- Total Revenue → "how big is the business?"
- Orders → "how busy were we?"
- AOV → "how big is the typical sale?"

---

## STEP 8 — Build the Revenue by Region Bar Chart (with Drill-Through)

### 8a. Create the chart
1. Add a **Clustered Bar Chart** to the middle-left of the canvas
2. **Y-axis** (or "Axis") → `stores[region]`
3. **X-axis** (or "Values") → `[Total Revenue]` measure
4. Sort by Total Revenue descending (click the `…` menu on the chart → Sort by → Total Revenue → Desc)

### 8b. Set up drill-through to store level

This is the key intermediate-level move:

1. Create a **new page** in the report → name it `Store Detail`
2. On the `Store Detail` page → drag `stores[store_name]` into the **Drill-through** field at the bottom of the Visualizations pane
3. On the `Store Detail` page, add:
   - A KPI card with `[Total Revenue]`
   - A bar chart of revenue by `category`
   - A line chart of monthly revenue
4. Back on the main page → right-click any bar in the region chart → **Drill through → Store Detail**

### Explanation

- **Drill-through** lets the CEO click a region (or a store name) and *jump* to a detailed page filtered just to that selection
- It's the "wow" feature — looks fancy but is just 3 clicks to set up
- The bar chart is horizontal because region names like "North East" are awkward when rotated

---

## STEP 9 — Build the Monthly Revenue Trend Line Chart

1. Add a **Line Chart** to the middle-right
2. **X-axis** → `dim_date[Date]` (or `MonthName` if you prefer Jan / Feb / Mar)
3. **Y-axis** → `[Total Revenue]` measure
4. **Legend** → `stores[region]` (gives one line per region, like Chart 1 in Day 6!)

### Polish
- Title → "Monthly Revenue Trend by Region"
- Y-axis → format as currency with `$k` units
- Data labels → ON (so the actual values appear on each point)
- Smooth line → OFF (real data shouldn't look like a cartoon curve)

### Explanation
- The line chart shows the **time dimension** — is the business growing, flat, or declining?
- Using `region` as the legend recreates your Day 6 chart inside Power BI — bonus consistency points

---

## STEP 10 — Add Slicers for Category and Region

1. Add a **Slicer** visual to the left edge of the page
2. Drag `products[category]` into it → that's your category slicer
3. Add another slicer for `stores[region]`
4. Set slicer style → **Dropdown** (Format → Slicer Settings → Style) to save space

### Explanation
- A **slicer** is an interactive filter the client clicks on
- When the CEO picks "Electronics", *every visual on the page* re-filters to electronics only
- Dropdown style > list style for slicers with more than 4 options (saves space)
- The 2 slicers cover the brief's exact requirement: Category + Region

---

## STEP 11 — (Bonus) Add a Category Donut + YTD Card

### Category Donut
1. Add a **Donut Chart**
2. Legend → `products[category]`
3. Values → `[Total Revenue]`

### YTD KPI Card
1. Add another **Card** visual next to the existing 3
2. Drag `[YTD Revenue]` measure into it
3. Title → "YTD Revenue"

### Explanation
- The donut shows revenue mix in a single glance — a common executive view
- The YTD card showcases the **DAX measure** the brief specifically required

---

## STEP 12 — Design the 1-Page Layout

Recommended layout (everything on ONE page):

```
+--------------------------------------------------------------+
|  RetailCo Q1 2024 Sales Audit          [Logo]                |
+--------------------------------------------------------------+
| [ Total Revenue ] [ Orders ] [ AOV ] [ YTD Revenue ]         |  ← 4 KPI cards
+--------------------------------------------------------------+
|  Slicers:                |   Monthly Revenue Trend           |
|   - Category             |   (line chart, 1 line per region) |
|   - Region               |                                   |
|                          |                                   |
+------------------+-------+-----------------------------------+
|  Revenue by Region (bar) |  Category Mix (donut)             |
|                          |                                   |
+--------------------------+-----------------------------------+
|  Footer: data updated YYYY-MM-DD · Continuiq                 |
+--------------------------------------------------------------+
```

### Design rules

- **Whitespace > squeezing things in.** Don't fill every pixel.
- **Same palette** as your Day 6 charts (Set2 or Continuiq indigo)
- **All titles in plain English** — never DAX-speak like "Sum of revenue"
- **Background:** very light grey or white. No dark themes for executive dashboards.
- **Font:** Segoe UI (Power BI's default) or Calibri — DO NOT use Comic Sans or Times
- **Alignment:** every visual edge should line up — use the alignment tools in the Format ribbon

### Explanation
- 1-page = a deliberate constraint that **forces you to choose what matters**
- Multi-page reports drift; single-page tells a complete story at a glance
- Title bar + KPI row + 2×2 grid of visuals is the universal executive dashboard pattern

---

## STEP 13 — Test the Interactivity

Click around like a CEO would:

- ✔ Click "Electronics" in the Category slicer → all 4 visuals update
- ✔ Click "West" in the Region slicer → trend line, donut, KPI cards all update
- ✔ Right-click "West" in the region bar → Drill through → Store Detail → see store-level data
- ✔ Click "Clear filters" (the eraser icon) → everything resets

### Explanation
- A dashboard that doesn't react to clicks is just a static report
- Power BI's killer feature is **cross-filtering** — clicking one visual filters all the others
- Test it like an end-user — if a click does something unexpected, fix it before delivering

---

## STEP 14 — Polish & Save

### Polish checklist
- [ ] Page name: `Executive Summary` (right-click the page tab → Rename)
- [ ] Hide the `Store Detail` page from view (right-click → Hide page) — drill-through still works
- [ ] All KPI cards aligned to the same horizontal line
- [ ] Slicers aligned vertically
- [ ] Chart titles consistent (Title Case, no abbreviations)
- [ ] Currency formatted as `$` with thousand separators
- [ ] Add a text box at the top with the report title: **"RetailCo Q1 2024 Sales Audit"**
- [ ] Add a text box at the bottom with: **"Source: Continuiq · Data as of 31-Mar-2024"**

### Save
`File → Save As` → `RetailCo_Dashboard.pbix`

### Explanation
- The little touches (alignment, title bar, footer) are what separates **"intern dashboard"** from **"professional dashboard"**
- Hiding `Store Detail` means it doesn't clutter the navigation — it's only reached via drill-through, exactly as intended

---

## Recommended Build Order

1. Install Power BI Desktop
2. Import clean_sales.csv (+ products, stores)
3. Create `dim_date` table (DAX `CALENDAR`)
4. Mark as date table
5. Build relationships in Model view
6. Write 5 DAX measures (Total Revenue, Orders, AOV, YTD, Margin)
7. Add 4 KPI cards
8. Add region bar chart + drill-through
9. Add monthly trend line chart
10. Add 2 slicers (Category, Region)
11. Add bonus donut + YTD card
12. Lay out the 1-page design
13. Test all interactions
14. Polish & save as `.pbix`

---

## Final Deliverables for Day 7

| File | Purpose |
|---|---|
| `RetailCo_Dashboard.pbix` | The final client deliverable |

That's it. One file. One page. One story.

---

## Bonus — Power BI Pro Moves

### Bonus 1 — Conditional formatting on KPIs
In a card's formatting → **Data colours → Conditional formatting** → set "if Total Revenue > $250k, green; else red". The KPI now changes colour based on performance.

### Bonus 2 — Tooltip pages
Create a hidden page → set it as a "tooltip page" → drag it onto a visual's "Tooltip" field. Now hovering over a bar shows a *mini-dashboard* instead of plain text.

### Bonus 3 — Bookmarks for "Reset filters"
**View → Bookmarks pane** → take a snapshot of the default state → add a Reset button that calls the bookmark.

### Bonus 4 — Publish to Power BI Service
`File → Publish → My Workspace`. Now the client can view your dashboard in a web browser (no Power BI Desktop needed).

---

## Common Day 7 Mistakes to Avoid

### ❌ Importing raw data instead of clean_sales.csv
All your Day 5 work is wasted. Always use the **cleaned** dataset.

### ❌ Not marking the date table as a date table
`TOTALYTD` returns blank → DAX measure is broken → brief requirement failed.

### ❌ Bi-directional relationships everywhere
Looks like it "makes things easier" but causes wrong totals. Stick to **single direction** unless you have a clear reason.

### ❌ Page bloat
Three pages is too many. The brief says **1-page layout**. Discipline yourself.

### ❌ Tiny fonts on KPI cards
The CEO sits 2m from a screen during the meeting. KPI numbers should be **36pt+**.

### ❌ Default visual titles
"Sum of revenue by region" is what Power BI generates. Replace with **"Revenue by Region — Q1 2024"**.

### ❌ Dark mode for executive reports
Looks cool, terrible for printing and projecting. Default to light backgrounds.

### ❌ Using calculated columns where measures would do
Calculated columns bloat the file. Use **measures** for aggregations.

---

## Real Industry Tip

In real companies:
- A Power BI dashboard is often the **only thing executives ever look at** from a data project
- Building it is 20% of the work; **explaining it** in the presentation is the other 80%
- A great dashboard answers questions the executive *didn't know they had*
- Always **publish** to the Power BI Service so the client can refresh it themselves later (no email attachments of `.pbix`)

> **You are not building a chart. You are building the executive's source of truth. Treat the layout like packaging — if it looks cheap, the numbers look cheap.**

---

## What Day 7 Sets You Up For

| Day | What you'll reuse from Day 7 |
|---|---|
| Presentation (Day 8) | The dashboard *is* the live demo |
| Career | Every analyst job uses Power BI / Tableau / Looker. Same patterns. |
| Q&A | KPI cards anchor every CEO question — "What's revenue?" → point at the card. |

> **Day 7 is the moment the entire week's work pays off. The CSV → SQL → Python → Pandas → Cleaning → Charts journey funnels into one screen. Make it count.**
