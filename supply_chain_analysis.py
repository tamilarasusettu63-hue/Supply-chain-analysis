"""
Supply chain analysis - Lesson 42 (Data Analytics, module 2)
Follows the process: Ask -> Prepare -> Process -> Analyse -> Share & Act

NOTE: The data is SYNTHETIC (generated below with a fixed random seed) so the
project is fully reproducible. Swap data/raw_orders.csv for a real extract and
re-run from the Process step to analyse real data.

Run:  python supply_chain_analysis.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA, CHARTS, OUT = HERE / "data", HERE / "charts", HERE / "outputs"
for d in (DATA, CHARTS, OUT):
    d.mkdir(exist_ok=True)

# ---------------------------------------------------------------- 1. ASK
# Business question : Which suppliers / lanes cause late or short deliveries,
#                     what do they cost, and what would it take to hit target?
# Success metric    : OTIF (on-time AND in-full) >= 95% of orders.
# Stakeholder       : Head of Procurement / Operations manager.
TARGET = 0.95
DELAY_COST_RATE = 0.01  # assumed cost: 1% of order value per day late

# ---------------------------------------------------------------- 2. PREPARE
# Generate a realistic, deliberately messy order extract.
rng = np.random.default_rng(42)
N = 1500
SUPPLIERS = {  # name: (P(late), P(short-shipped))
    "Apex Components": (0.10, 0.04),
    "Blueline Metals": (0.30, 0.20),
    "Cobalt Plastics": (0.09, 0.05),
    "Delta Packaging": (0.17, 0.08),
    "Evergreen Textiles": (0.22, 0.12),
}
names = list(SUPPLIERS)
supplier = rng.choice(names, N, p=[0.25, 0.20, 0.20, 0.20, 0.15])
region = rng.choice(["North", "South", "East", "West"], N)
mode = rng.choice(["Road", "Rail", "Air"], N, p=[0.55, 0.30, 0.15])
order_date = pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 240, N), unit="D")

base_days = pd.Series(mode).map({"Road": 5, "Rail": 8, "Air": 2}).to_numpy()
promised_days = base_days + rng.integers(0, 3, N)
p_late = np.array([SUPPLIERS[s][0] for s in supplier])
p_late = p_late + np.where((mode == "Rail") & (region == "East"), 0.25, 0.0)  # a bad lane
is_late = rng.random(N) < p_late
delay = np.where(is_late, rng.integers(1, 8, N), 0)
early = (~is_late) & (rng.random(N) < 0.15)
actual_days = promised_days + delay - early.astype(int)

qty = rng.integers(100, 1000, N)
p_short = np.array([SUPPLIERS[s][1] for s in supplier])
short = rng.random(N) < p_short
delivered = np.where(short, (qty * rng.uniform(0.70, 0.97, N)).astype(int), qty)
unit_cost = np.round(rng.uniform(5, 40, N), 2)
freight = np.round(qty * pd.Series(mode).map({"Road": 0.8, "Rail": 0.5, "Air": 3.2}).to_numpy(), 2)

raw = pd.DataFrame({
    "order_id": [f"PO-{i:05d}" for i in range(1, N + 1)],
    "supplier": supplier,
    "region": region,
    "ship_mode": mode,
    "order_date": order_date,
    "promised_date": order_date + pd.to_timedelta(promised_days, unit="D"),
    "actual_date": order_date + pd.to_timedelta(actual_days, unit="D"),
    "qty_ordered": qty,
    "qty_delivered": delivered.astype(float),
    "unit_cost": unit_cost,
    "freight_cost": freight,
})

# Inject realistic data-quality problems
messy = raw["supplier"].copy()
idx = rng.choice(N, int(0.08 * N), replace=False)
messy.iloc[idx] = messy.iloc[idx].str.lower()
idx = rng.choice(N, int(0.05 * N), replace=False)
messy.iloc[idx] = "  " + messy.iloc[idx] + " "
raw["supplier"] = messy
raw.loc[rng.choice(N, 30, replace=False), "qty_delivered"] = np.nan            # missing qty
raw.loc[rng.choice(N, 20, replace=False), "actual_date"] = pd.NaT              # not delivered yet
bad = rng.choice(N, 10, replace=False)
raw.loc[bad, "actual_date"] = raw.loc[bad, "order_date"] - pd.Timedelta(days=2)  # impossible dates
raw = pd.concat([raw, raw.sample(45, random_state=1)], ignore_index=True)       # duplicates
raw = raw.sample(frac=1, random_state=7).reset_index(drop=True)
raw.to_csv(DATA / "raw_orders.csv", index=False)

# ---------------------------------------------------------------- 3. PROCESS
df = pd.read_csv(DATA / "raw_orders.csv", parse_dates=["order_date", "promised_date", "actual_date"])
log = [("Raw rows loaded", len(df), "")]

df["supplier"] = df["supplier"].str.strip().str.title()
log.append(("Standardised supplier names", len(df), f"{df['supplier'].nunique()} unique suppliers after fix"))

before = len(df)
df = df.drop_duplicates(subset="order_id")
log.append(("Removed duplicate order_ids", len(df), f"-{before - len(df)} rows"))

before = len(df)
df = df.dropna(subset=["actual_date"])
log.append(("Dropped orders with no delivery date (still open)", len(df), f"-{before - len(df)} rows"))

before = len(df)
df = df[df["actual_date"] >= df["order_date"]]
log.append(("Dropped impossible dates (delivered before ordered)", len(df), f"-{before - len(df)} rows"))

# Features
df["delay_days"] = (df["actual_date"] - df["promised_date"]).dt.days
df["on_time"] = df["delay_days"] <= 0
df["in_full"] = (df["qty_delivered"] >= df["qty_ordered"]).astype("boolean")
df.loc[df["qty_delivered"].isna(), "in_full"] = pd.NA    # unknown, not assumed
df["order_value"] = df["qty_ordered"] * df["unit_cost"]
df["delay_cost"] = df["order_value"] * DELAY_COST_RATE * df["delay_days"].clip(lower=0)
n_missing_qty = int(df["qty_delivered"].isna().sum())
log.append(("Kept rows with missing delivered qty but excluded them from in-full/OTIF",
            len(df), f"{n_missing_qty} rows not imputed"))

otif_df = df.dropna(subset=["qty_delivered"]).copy()
otif_df["in_full"] = otif_df["in_full"].astype(bool)
otif_df["otif"] = otif_df["on_time"] & otif_df["in_full"]

pd.DataFrame(log, columns=["step", "rows_remaining", "note"]).to_csv(OUT / "cleaning_log.csv", index=False)
df.to_csv(DATA / "clean_orders.csv", index=False)

# ---------------------------------------------------------------- 4. ANALYSE
overall = {
    "orders_analysed": int(len(df)),
    "on_time_rate": float(df["on_time"].mean()),
    "in_full_rate": float(otif_df["in_full"].mean()),
    "otif_rate": float(otif_df["otif"].mean()),
    "total_delay_cost": float(df["delay_cost"].sum()),
    "avg_delay_when_late_days": float(df.loc[~df["on_time"], "delay_days"].mean()),
}

by_sup = (df.groupby("supplier")
          .agg(orders=("order_id", "count"), on_time_rate=("on_time", "mean"),
               delay_cost=("delay_cost", "sum"))
          .join(otif_df.groupby("supplier").agg(in_full_rate=("in_full", "mean"),
                                                otif_rate=("otif", "mean"),
                                                otif_orders=("otif", "count")))
          .sort_values("otif_rate"))
by_sup["share_of_delay_cost"] = by_sup["delay_cost"] / by_sup["delay_cost"].sum()
by_sup.round(4).to_csv(OUT / "kpi_by_supplier.csv")

by_mode_region = 1 - df.pivot_table(index="ship_mode", columns="region", values="on_time", aggfunc="mean")
by_mode_region.round(4).to_csv(OUT / "late_rate_mode_by_region.csv")
by_sup_region = 1 - df.pivot_table(index="supplier", columns="region", values="on_time", aggfunc="mean")
by_sup_region.round(4).to_csv(OUT / "late_rate_supplier_by_region.csv")

worst_lane = by_mode_region.stack().idxmax()
worst_lane_rate = float(by_mode_region.stack().max())
rail_east = df[(df["ship_mode"] == "Rail") & (df["region"] == "East")]
rest = df.drop(rail_east.index)

# Scenario: bring the two weakest suppliers up to the average OTIF of the other three
weak = list(by_sup.index[:2])
strong_avg = float(otif_df[~otif_df["supplier"].isin(weak)]["otif"].mean())
w = otif_df["supplier"].value_counts()
scenario_otif = float(sum((strong_avg if s in weak else by_sup.loc[s, "otif_rate"]) * w[s] for s in w.index) / w.sum())

insights = {
    "target_otif": TARGET,
    "overall": overall,
    "worst_two_suppliers_by_otif": weak,
    "weakest_supplier_otif": float(by_sup["otif_rate"].iloc[0]),
    "best_supplier_otif": float(by_sup["otif_rate"].iloc[-1]),
    "top_supplier_share_of_delay_cost": float(by_sup["share_of_delay_cost"].max()),
    "top_supplier_by_delay_cost": str(by_sup["delay_cost"].idxmax()),
    "worst_lane": {"mode": worst_lane[0], "region": worst_lane[1], "late_rate": worst_lane_rate},
    "rail_east_orders": int(len(rail_east)),
    "rail_east_late_rate": float(1 - rail_east["on_time"].mean()),
    "rest_late_rate": float(1 - rest["on_time"].mean()),
    "rail_east_share_of_delay_cost": float(rail_east["delay_cost"].sum() / df["delay_cost"].sum()),
    "scenario_otif_if_two_weakest_match_other_three": scenario_otif,
    "assumption": f"Delay cost = {DELAY_COST_RATE:.0%} of order value per day late (assumed, not measured).",
    "data_is_synthetic": True,
}
(OUT / "insights.json").write_text(json.dumps(insights, indent=2))

# ---------------------------------------------------------------- 5. SHARE
BLUE, ORANGE, INK, INK2, GRID, AXIS = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK})

def clean_axes(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)

# Chart 1: OTIF by supplier vs target
fig, ax = plt.subplots(figsize=(9, 4.8))
d = by_sup.sort_values("otif_rate")
bars = ax.barh(d.index, d["otif_rate"] * 100, color=BLUE, height=0.55)
ax.axvline(TARGET * 100, color=INK2, lw=1.2, ls="--")
ax.text(TARGET * 100 + 0.5, len(d) - 0.45, f"Target {TARGET:.0%}", color=INK2, fontsize=9, va="bottom")
for b, v in zip(bars, d["otif_rate"]):
    ax.text(v * 100 + 0.8, b.get_y() + b.get_height() / 2, f"{v:.0%}", va="center", fontsize=10)
ax.set_xlim(0, 105)
ax.set_xlabel("OTIF rate (% of orders on time AND in full)")
ax.set_title("No supplier reaches the 95% OTIF target; two are far behind",
             loc="left", fontsize=12, fontweight="bold")
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); clean_axes(ax)
fig.tight_layout(); fig.savefig(CHARTS / "1_otif_by_supplier.png", dpi=160); plt.close(fig)

# Chart 2: late-rate heatmap, shipping mode x region (single-hue sequential blue)
from matplotlib.colors import LinearSegmentedColormap
seq = LinearSegmentedColormap.from_list("blue_seq", ["#cce3fd", "#84b9f3", "#338ced", "#1757ac", "#0e3d7e"])
fig, ax = plt.subplots(figsize=(7.5, 4))
m = by_mode_region.loc[["Road", "Rail", "Air"]]
im = ax.imshow(m.values * 100, cmap=seq, vmin=0, vmax=max(60, m.values.max() * 100), aspect="auto")
ax.set_xticks(range(m.shape[1]), m.columns); ax.set_yticks(range(m.shape[0]), m.index)
for i in range(m.shape[0]):
    for j in range(m.shape[1]):
        v = m.values[i, j] * 100
        ax.text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=11,
                color="#ffffff" if v > 35 else INK)
ax.set_title("Rail into the East region is the problem lane", loc="left", fontsize=12, fontweight="bold")
ax.set_xlabel("Region"); ax.set_ylabel("Ship mode")
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
cb = fig.colorbar(im, ax=ax); cb.set_label("% of orders late"); cb.outline.set_visible(False)
fig.tight_layout(); fig.savefig(CHARTS / "2_late_rate_mode_region.png", dpi=160); plt.close(fig)

# Chart 3: Pareto of delay cost by supplier
p = by_sup.sort_values("delay_cost", ascending=False)
cum = p["delay_cost"].cumsum() / p["delay_cost"].sum() * 100
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.bar(p.index, p["delay_cost"] / 1000, color=BLUE, width=0.55)
ax.set_ylabel("Delay cost (thousand, assumed 1%/day late)")
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True); clean_axes(ax)
# single axis only: the cumulative share is printed in the labels instead of a second axis
for i, (name, v) in enumerate(p["delay_cost"].items()):
    ax.text(i, v / 1000 + p["delay_cost"].max() / 1000 * 0.02,
            f"{v / 1000:,.0f}k\n(cum. {cum.iloc[i]:.0f}%)", ha="center", fontsize=9)
ax.set_ylim(0, p["delay_cost"].max() / 1000 * 1.25)
top = p["delay_cost"].idxmax()
ax.set_title(f"{top} is the largest source of delay cost ({p['delay_cost'].max() / p['delay_cost'].sum():.0%}), but it is spread widely",
             loc="left", fontsize=11, fontweight="bold")
plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
fig.tight_layout(); fig.savefig(CHARTS / "3_delay_cost_pareto.png", dpi=160); plt.close(fig)

# Console summary
pd.set_option("display.width", 160)
print("=== CLEANING LOG ===");  print(pd.DataFrame(log, columns=["step", "rows", "note"]).to_string(index=False))
print("\n=== OVERALL ===");     print(json.dumps(overall, indent=2))
print("\n=== BY SUPPLIER ===");  print(by_sup.round(3).to_string())
print("\n=== LATE RATE: MODE x REGION ===");  print(by_mode_region.round(3).to_string())
print("\n=== INSIGHTS ===");    print(json.dumps(insights, indent=2))
