# Day 6 — Data Visualisation Step-by-Step

**Goal:** Take your cleaned dataset (`clean_sales.csv` from Day 5) and produce **4 publication-quality charts** that tell the Q1 story to a CEO who has 5 minutes.

You must deliver:

1. `retailco_data_visualization.ipynb` — the notebook
2. `charts/` folder with **4 high-quality PNGs**:
   - `chart1_monthly_revenue_by_region.png` (Matplotlib line)
   - `chart2_category_revenue_breakdown.png` (Matplotlib bar)
   - `chart3_store_performance_heatmap.png` (Seaborn heatmap)
   - `chart4_discount_vs_revenue.png` (Seaborn scatter)

Every chart must have a **title, axis labels, and a one-line insight annotation**.

> **The Day 6 mindset:** A chart is not "the data drawn on a screen". A chart is *an answer to a question*. Always ask: **"What story does this chart tell?"** before finalising it.

---

## STEP 1 — Install & Import the Libraries

```python
# install once (skip if already installed)
# !pip install pandas matplotlib seaborn

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
```

### Explanation
- `matplotlib` → the core Python plotting library (low-level, total control)
- `seaborn` → built on top of matplotlib, prettier defaults, great for statistical plots
- We use **Matplotlib for trend/bar charts** (Charts 1 & 2) and **Seaborn for heatmap/scatter** (Charts 3 & 4)
- That's exactly what the brief asks for

---

## STEP 2 — Set Global Style Defaults

```python
sns.set_theme(style="whitegrid", context="talk")

plt.rcParams.update({
    "figure.figsize":      (10, 6),
    "figure.dpi":          120,
    "savefig.dpi":         200,
    "savefig.bbox":        "tight",
    "axes.titlesize":      14,
    "axes.labelsize":      12,
    "axes.spines.top":     False,
    "axes.spines.right":   False,
    "font.family":         "DejaVu Sans",
})

PALETTE = sns.color_palette("Set2")
```

### Explanation
- Setting style **once at the top** means all 4 charts look consistent
- `style="whitegrid"` → light grid lines (helps read values without clutter)
- `savefig.dpi=200` → high resolution PNGs (looks crisp on slides and zoom)
- `spines.top/right = False` → removes the top + right borders for a cleaner look
- `Set2` palette is colour-blind friendly

> **Consistency matters.** A deck where every chart has a different font and colour scheme screams "intern". A deck where all 4 charts share a palette screams "consultant".

---

## STEP 3 — Load the Clean Data

```python
df = pd.read_csv("../Day 5/clean_sales.csv")

# make sure dates and numbers are real types, not strings
df["sale_date"]    = pd.to_datetime(df["sale_date"], errors="coerce")
df["revenue"]      = pd.to_numeric(df["revenue"],   errors="coerce")
df["discount_pct"] = pd.to_numeric(df["discount_pct"], errors="coerce").fillna(0)
df["month"]        = df["sale_date"].dt.to_period("M").astype(str)

print(df.shape)
df.head()
```

### Explanation
- We re-cast `sale_date`, `revenue`, `discount_pct` to be safe — CSV reading sometimes brings numbers back as text
- `.dt.to_period("M")` creates `2024-01`, `2024-02`, `2024-03` — perfect for grouping by month
- `df.shape` confirms you've got ~278 rows × ~20 cols (after Day 5's cleaning)

---

## STEP 4 — Create the Output Folder

```python
OUT = Path("charts")
OUT.mkdir(exist_ok=True)
```

### Explanation
- `Path("charts").mkdir(exist_ok=True)` creates the folder if it doesn't exist, but doesn't error if it already does
- All 4 PNGs will be saved here

---

## STEP 5 — Chart 1: Monthly Revenue by Region (Matplotlib Line)

**Question this chart answers:** *"Did each region's revenue go up, flat, or down across Q1?"*

```python
# 1. Prepare the data
monthly = (
    df.groupby(["month", "region"], as_index=False)["revenue"].sum()
)

# 2. Plot
fig, ax = plt.subplots(figsize=(11, 6))

for i, region in enumerate(sorted(monthly["region"].unique())):
    sub = monthly[monthly["region"] == region]
    ax.plot(sub["month"], sub["revenue"],
            marker="o", linewidth=2.5,
            color=PALETTE[i], label=region)

# 3. Cosmetic polish
ax.set_title("Monthly Revenue by Region — Q1 2024", fontweight="bold", pad=15)
ax.set_xlabel("Month")
ax.set_ylabel("Revenue ($)")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:.0f}k"))
ax.legend(title="Region", loc="upper left", frameon=True)
ax.grid(alpha=.3)

# 4. Insight annotation
fig.text(0.5, -0.02,
         "Insight: West shows the strongest March rebound; North East declines steadily.",
         ha="center", style="italic", fontsize=10, color="#444")

# 5. Save
fig.savefig(OUT / "chart1_monthly_revenue_by_region.png",
            dpi=200, bbox_inches="tight")
plt.show()
```

### Explanation

- **Line chart** = the right choice for *trend over time*
- `marker="o"` adds dots so each month is clearly visible
- The y-axis formatter `${x/1000:.0f}k` turns `30000` into `$30k` — much more readable
- The insight annotation lives **outside** the plot area (so it doesn't cover data)
- One line per region → instantly shows which region is winning/losing

> **Story check:** A reader who sees only this chart should be able to answer "how did each region perform in Q1?" without reading anything else.

---

## STEP 6 — Chart 2: Category Revenue Breakdown (Matplotlib Horizontal Bar)

**Question this chart answers:** *"Which product categories drive the most revenue?"*

```python
# 1. Prepare the data
cat = (
    df.groupby("category", as_index=False)["revenue"].sum()
      .sort_values("revenue", ascending=True)   # ascending → biggest at top
)

# 2. Plot
fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.barh(cat["category"], cat["revenue"],
               color=PALETTE[:len(cat)], edgecolor="white", linewidth=1.2)

# 3. Add value labels at the end of each bar
for bar in bars:
    w = bar.get_width()
    ax.text(w + max(cat["revenue"]) * 0.01, bar.get_y() + bar.get_height()/2,
            f"${w/1000:,.1f}k", va="center", fontsize=10)

# 4. Polish
ax.set_title("Total Revenue by Category — Q1 2024", fontweight="bold", pad=15)
ax.set_xlabel("Revenue ($)")
ax.set_ylabel("")
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:.0f}k"))
ax.spines["left"].set_visible(False)
ax.tick_params(left=False)
ax.grid(axis="x", alpha=.3)

# 5. Insight
fig.text(0.5, -0.02,
         "Insight: Electronics + Furniture together account for the bulk of Q1 revenue.",
         ha="center", style="italic", fontsize=10, color="#444")

# 6. Save
fig.savefig(OUT / "chart2_category_revenue_breakdown.png",
            dpi=200, bbox_inches="tight")
plt.show()
```

### Explanation

- **Horizontal bar** > vertical bar when category names are long (no rotated text)
- Sorted ascending so the **biggest bar is at the top** — that's how humans read charts
- Value labels at the end of each bar mean the reader doesn't have to look at the axis
- Hiding the left spine makes the chart breathe

> **Story check:** Anyone glancing at this can rank the 4 categories in 2 seconds.

---

## STEP 7 — Chart 3: Store Performance Heatmap (Seaborn)

**Question this chart answers:** *"Which stores are hot vs cold, and is performance consistent across months?"*

```python
# 1. Prepare a pivot: rows=stores, cols=months, values=revenue
heatmap_data = (
    df.pivot_table(index="store_name", columns="month",
                   values="revenue", aggfunc="sum")
      .fillna(0)
)

# we want the worst store at the bottom and best at the top
heatmap_data = heatmap_data.loc[heatmap_data.sum(axis=1).sort_values().index]

# 2. Plot
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(heatmap_data,
            cmap="YlGnBu",
            annot=True,
            fmt=".0f",
            linewidths=.5,
            linecolor="white",
            cbar_kws={"label": "Revenue ($)"},
            ax=ax)

# 3. Polish
ax.set_title("Store Performance by Month — Q1 2024", fontweight="bold", pad=15)
ax.set_xlabel("Month")
ax.set_ylabel("Store")

# 4. Insight
fig.text(0.5, -0.02,
         "Insight: LA Flagship dominates every month; SF Downtown and Brooklyn Hub need attention.",
         ha="center", style="italic", fontsize=10, color="#444")

# 5. Save
fig.savefig(OUT / "chart3_store_performance_heatmap.png",
            dpi=200, bbox_inches="tight")
plt.show()
```

### Explanation

- A **heatmap** is the right choice for a 2D grid (store × month)
- `cmap="YlGnBu"` → yellow (low) → green → blue (high) — colour-blind safe + intuitive
- `annot=True` adds the actual numeric value inside each cell — readers don't have to interpret colour alone
- We **sort rows by total revenue** so the eye flows naturally from worst (bottom) to best (top)

> **Story check:** A heatmap is your single best chart for spotting consistency vs spikes. If a store has one bright cell among dark ones, that's a flag for "one-off luck", not real performance.

---

## STEP 8 — Chart 4: Discount % vs Revenue Scatter (Seaborn)

**Question this chart answers:** *"Do discounts actually drive higher revenue, or are we giving money away?"*

```python
# 1. Plot
fig, ax = plt.subplots(figsize=(10, 6))
sns.scatterplot(
    data=df,
    x="discount_pct",
    y="revenue",
    hue="region",
    size="quantity",
    sizes=(30, 250),
    alpha=.7,
    palette="Set2",
    ax=ax,
)

# 2. Add a regression line to test the relationship
sns.regplot(
    data=df, x="discount_pct", y="revenue",
    scatter=False, ax=ax,
    line_kws={"color": "red", "linestyle": "--", "linewidth": 2},
)

# 3. Polish
ax.set_title("Does Discount Drive Revenue? — Q1 2024", fontweight="bold", pad=15)
ax.set_xlabel("Discount (%)")
ax.set_ylabel("Revenue per Transaction ($)")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:.1f}k"))
ax.legend(title="Region", loc="upper right", frameon=True)

# 4. Insight
fig.text(0.5, -0.02,
         "Insight: The trend line is nearly flat — heavier discounts do NOT systematically raise revenue.",
         ha="center", style="italic", fontsize=10, color="#444")

# 5. Save
fig.savefig(OUT / "chart4_discount_vs_revenue.png",
            dpi=200, bbox_inches="tight")
plt.show()
```

### Explanation

- **Scatter** = the right choice for relationship between two numeric variables
- `hue="region"` colours each point by region — extra dimension for free
- `size="quantity"` makes bigger orders into bigger dots → another free dimension
- The **red dashed regression line** is the punchline — if it's flat, discounts don't work
- This is the **most insight-loaded chart** of the four, because it challenges a common assumption

> **Story check:** This chart often surprises clients. They assume discounts drive sales — the data may say otherwise.

---

## STEP 9 — Verify the Output

```python
list((OUT).iterdir())
```

You should see all 4 PNGs in the `charts/` folder.

Open each one in a viewer (not just the notebook) and check:

- ✔ Title is **plain English**, not "df_blah_blah"
- ✔ Axes have labels with units
- ✔ The insight sentence is visible below the chart
- ✔ Resolution is sharp at full screen
- ✔ Colour palette is consistent across all 4

### Explanation
- A chart that looks good in Jupyter can look terrible when embedded in a slide deck
- Always open the **final PNG** at full size before declaring done

---

## STEP 10 — Save the Notebook

`File → Save As` → `retailco_data_visualization.ipynb`

Inside the notebook, add **markdown cells** above each chart with:

- The question the chart answers (e.g. *"Q3 — Are stores consistent across months?"*)
- The data prep step in plain English
- The insight you ended up with

### Explanation
- The notebook is your **proof of work** — markers see your thought process, not just the output
- A `.ipynb` with no markdown looks like a code dump. With markdown, it looks like a report.

---

## Recommended Notebook Structure

1. Imports + style setup
2. Load `clean_sales.csv`
3. Sanity checks (`df.head()`, `df.info()`)
4. Create `charts/` folder
5. **Chart 1** — Monthly revenue by region (Matplotlib line)
6. **Chart 2** — Category revenue breakdown (Matplotlib horizontal bar)
7. **Chart 3** — Store performance heatmap (Seaborn)
8. **Chart 4** — Discount vs revenue scatter (Seaborn)
9. Final cell: confirmation print + list of saved files

---

## Final Deliverables for Day 6

| File | Purpose |
|---|---|
| `Day6/retailco_data_visualization.ipynb` | Notebook with all 4 charts |
| `Day6/charts/chart1_monthly_revenue_by_region.png` | Line chart |
| `Day6/charts/chart2_category_revenue_breakdown.png` | Horizontal bar |
| `Day6/charts/chart3_store_performance_heatmap.png` | Heatmap |
| `Day6/charts/chart4_discount_vs_revenue.png` | Scatter + regression |

---

## Bonus Chart Ideas (If You Have Time)

### Bonus 1 — Top 5 products bar (horizontal)
```python
top5 = (df.groupby("product_name")["revenue"].sum()
          .nlargest(5).sort_values())
fig, ax = plt.subplots(figsize=(9,5))
top5.plot.barh(ax=ax, color=PALETTE)
ax.set_title("Top 5 Products by Revenue")
fig.savefig(OUT/"bonus_top5_products.png", dpi=200, bbox_inches="tight")
```

### Bonus 2 — Salesperson leaderboard
```python
sp = df.groupby("salesperson")["revenue"].sum().sort_values()
sp.plot.barh(figsize=(9,5), color=PALETTE[1])
plt.title("Total Revenue by Salesperson")
plt.savefig(OUT/"bonus_salesperson_leaderboard.png", dpi=200, bbox_inches="tight")
```

### Bonus 3 — Region share donut
```python
share = df.groupby("region")["revenue"].sum()
fig, ax = plt.subplots(figsize=(7,7))
ax.pie(share, labels=share.index, autopct="%1.1f%%",
       colors=PALETTE, wedgeprops=dict(width=0.4))
ax.set_title("Revenue Share by Region")
fig.savefig(OUT/"bonus_region_share.png", dpi=200, bbox_inches="tight")
```

---

## Common Day 6 Mistakes to Avoid

### ❌ Forgetting `bbox_inches="tight"` when saving
Your chart will get cropped or have huge white margins. Always:
```python
fig.savefig(path, dpi=200, bbox_inches="tight")
```

### ❌ Low DPI
`dpi=72` looks terrible on a presentation screen. Use **dpi=200+** for slides.

### ❌ Default chart titles like `Sum of revenue grouped by region`
Replace with **plain English**: *"Monthly Revenue by Region — Q1 2024"*.

### ❌ No insight annotation
The brief explicitly requires it. A chart without an insight is just a picture.

### ❌ Inconsistent colours across charts
If "Midwest" is green in Chart 1, it should be green in Chart 3. Define your `PALETTE` once and reuse it.

### ❌ Chart junk
No 3D effects. No gradient fills. No drop shadows. No clip-art. Just data + labels.

### ❌ Using `plt.show()` then `fig.savefig()`
`plt.show()` can close the figure on some backends → the savefig writes blank. Always **savefig first, then show**.

---

## Real Industry Tip

In real consulting / data work:
- **Charts are the deliverable.** The client never reads your code; they look at your charts.
- A **bad chart with the right number** is worse than a **good chart with the same number** — because no one will read it.
- Senior analysts spend more time on chart polish than on the analysis itself. That ratio is correct.
- The **1-line insight annotation** is the difference between "intern output" and "consultant output". Always include it.

> **Your charts are the only part of this project the CEO will remember. Treat them like the headline of the report — because that's what they are.**

---

## What Day 6 Sets You Up For

| Day | What you'll reuse from Day 6 |
|---|---|
| Day 7 (Power BI) | Same chart types — line, bar, heatmap-style matrix, scatter |
| Day 7 (Power BI) | Same insight-first thinking ("what story does this tell?") |
| Presentation | These 4 PNGs go directly into your deck |
| Career | This is the literal skill you'll use forever — making data tell a story |

> **One dataset. Four charts. One story. Day 6 is where the analysis becomes a narrative.**
