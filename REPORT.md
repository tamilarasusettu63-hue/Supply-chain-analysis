# Supply Chain Analysis: from question to decision

Lesson 42 · Data Analytics · Module 2
Process followed: **Ask → Prepare → Process → Analyse → Share and Act**

> Data note: the dataset is **synthetic** (1,545 raw purchase-order rows generated with a fixed random seed in `supply_chain_analysis.py`). The findings describe this practice dataset, not a real company. The same code runs on a real order extract if you replace `data/raw_orders.csv`.

---

## 1. Ask: define the problem and success metric

| Item | Definition |
|---|---|
| Business question | Which suppliers and shipping lanes cause late or short deliveries, what do they cost, and what would it take to reach the delivery target? |
| Success metric | **OTIF** (On Time In Full): share of orders delivered on or before the promised date AND with the full quantity |
| Target | OTIF of 95% or higher |
| Stakeholder | Head of Procurement and the Operations manager |

## 2. Prepare: collect relevant data

One table of purchase orders: order ID, supplier, region, ship mode, order / promised / actual dates, quantity ordered and delivered, unit cost and freight cost. Five suppliers, four regions, three ship modes. The raw file contains realistic problems on purpose: duplicates, missing values, inconsistent text and impossible dates.

## 3. Process: clean and transform

Full log in `outputs/cleaning_log.csv`.

| Step | Rows left | Effect |
|---|---|---|
| Raw rows loaded | 1,545 | |
| Standardised supplier names (trim, title case) | 1,545 | 5 unique suppliers after fix |
| Removed duplicate order IDs | 1,500 | 45 removed |
| Dropped orders with no delivery date (still open) | 1,480 | 20 removed |
| Dropped impossible dates (delivered before ordered) | 1,470 | 10 removed |
| Missing delivered quantity | 1,470 | 28 rows kept for on-time, **excluded** from in-full and OTIF (not guessed) |

Fields added: `delay_days`, `on_time`, `in_full`, `otif`, `order_value`, `delay_cost`.

## 4. Analyse: find patterns and answers

**Overall (1,470 orders):** on-time 81.2%, in-full 90.8%, **OTIF 74.0%** against a 95% target. When an order is late, it is late by 3.9 days on average.

| Supplier | Orders | On-time | In-full | OTIF | Share of delay cost |
|---|---|---|---|---|---|
| Apex Components | 380 | 88.4% | 96.3% | 84.8% | 20% |
| Cobalt Plastics | 293 | 87.4% | 95.2% | 83.4% | 15% |
| Delta Packaging | 286 | 81.5% | 90.4% | 73.0% | 18% |
| Evergreen Textiles | 230 | 74.3% | 86.2% | 63.8% | 20% |
| Blueline Metals | 281 | 70.1% | 82.8% | **58.6%** | **26%** |

Findings:

1. **No supplier reaches 95% OTIF.** The best (Apex) is at 85%.
2. **Blueline Metals and Evergreen Textiles are the weakest**, and both fail on both dimensions: late *and* short-shipped.
3. **Rail into the East region is the worst lane.** 32.5% of its 114 orders are late, against 17.7% for all other lanes, and it carries 15.5% of total delay cost.
4. Delay cost is spread across suppliers (largest share is 26%), so there is no single quick fix.
5. Air into the North shows 29% late, but that cell has only 56 orders, so treat it as a watch item, not a conclusion.

Delay cost uses an **assumed** rate of 1% of order value per day late (total 137.6 thousand in the dataset's currency units). It is an assumption, not a measured cost.

## 5. Share and Act: visualise, present and recommend

Charts: `charts/1_otif_by_supplier.png`, `charts/2_late_rate_mode_region.png`, `charts/3_delay_cost_pareto.png`.

**Recommendations**

1. **Start performance improvement plans with Blueline Metals and Evergreen Textiles.** Agree a monthly OTIF target and review it with them. Both need work on quantity accuracy as well as timing.
2. **Fix the Rail to East lane.** Options: add buffer days to the promised date for that lane, move urgent East orders to Road (17% late), or review the rail carrier.
3. **Set up a weekly OTIF view** by supplier and lane so problems show up in days, not at quarter end.
4. **Reset expectations.** In a simple scenario where the two weakest suppliers match the average of the other three, overall OTIF rises from 74.0% to about **80.8%**. That is a big gain but still about 14 points short of 95%, so reaching the target also needs improvement at every supplier, or a more realistic target.

## Choices I made and why

- **OTIF as the metric**, because it counts a late order and a short order as failures, which matches what the customer experiences.
- **Excluded rows with missing delivered quantity from in-full/OTIF** instead of filling in values, because guessing would bias the metric. This affected 28 rows (under 2%).
- **Dropped open orders and impossible dates** rather than correcting them, since there is no reliable way to know the true date.
- **Kept the charts simple:** one idea per chart, a single colour, direct labels, and one axis only.
- **Flagged the cost assumption** (1% per day) openly rather than presenting it as fact.

## One thing I would do differently next time

Use a real dataset and agree the delay-cost rate with Finance before analysing. With real data I would also test whether the Rail to East gap is statistically solid and break results down by product category, instead of relying on one assumed cost rate and one summary view.

## Files in this submission

| File | What it is |
|---|---|
| `supply_chain_analysis.py` | All the code (data generation, cleaning, analysis, charts) |
| `data/raw_orders.csv`, `data/clean_orders.csv` | Before and after cleaning |
| `outputs/*.csv`, `outputs/insights.json` | Cleaning log, KPI tables, headline numbers |
| `charts/*.png` | The three charts (screenshots of the results) |
| `REPORT.md` | This write-up |
| `LINKEDIN_POST.md` | Ready-to-post LinkedIn text and description |
