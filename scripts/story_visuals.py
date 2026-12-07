"""Draft story icons -> draft/img/*.svg (ice_circles, calendar_days, waffle_17, co2_blocks).

Run from anywhere:  python scripts/story_visuals.py
Reads only committed CSVs in data/processed. No network. Icon size is fixed; only the count changes.
"""
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Circle, Rectangle

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data" / "processed"
OUT = ROOT / "draft" / "img"
OUT.mkdir(parents=True, exist_ok=True)

# colours (draft placeholders, team will choose)
FILL, EMPTY, INK = "#2b6f9e", "#dde6ec", "#243746"

for name in ("q1_summary", "q2_spring_link", "q3_co2_rate", "yearly"):
    if not (PROC / f"{name}.csv").exists():
        raise SystemExit(f"missing data/processed/{name}.csv")

q1 = pd.read_csv(PROC / "q1_summary.csv").set_index("item")
q2 = pd.read_csv(PROC / "q2_spring_link.csv").set_index("step")
q3 = pd.read_csv(PROC / "q3_co2_rate.csv").set_index("break_year")
yearly = pd.read_csv(PROC / "yearly.csv").set_index("year")


def save(fig, name):
    fig.savefig(OUT / name, format="svg", bbox_inches="tight", transparent=True)
    plt.close(fig)


def grid(ax, n_total, n_fill, cols, x0=0.0, y0=0.0, size=1.0, gap=0.2):
    """Draw n_total equal squares, first n_fill filled (row by row from top-left)."""
    rows = math.ceil(n_total / cols)
    for i in range(n_total):
        r, c = divmod(i, cols)
        ax.add_patch(Rectangle((x0 + c * (size + gap), y0 - (r + 1) * (size + gap)), size, size,
                               color=FILL if i < n_fill else EMPTY, lw=0))
    return cols * (size + gap), rows * (size + gap)


# 1) two circles, area proportional to September ice extent
thr = 7.207
recent = round(yearly.loc[2016:2025, "september_ice_extent"].mean(), 3)
print("threshold (1980s) Mkm2:", thr, "| 2016-2025 Sept mean Mkm2:", recent)
fig, ax = plt.subplots(figsize=(6, 3.4))
k = 0.55  # radius = k * sqrt(area)
r1, r2 = k * math.sqrt(thr), k * math.sqrt(recent)
ax.add_patch(Circle((r1, r1), r1, color=FILL))
ax.add_patch(Circle((2 * r1 + 0.6 + r2, r1), r2, color=FILL, alpha=0.55))
ax.text(r1, r1, f"{thr:.2f}".replace(".", ","), ha="center", va="center", color="white", fontsize=18, weight="bold")
ax.text(2 * r1 + 0.6 + r2, r1, f"{recent:.2f}".replace(".", ","), ha="center", va="center", color="white", fontsize=18, weight="bold")
ax.text(r1, -0.25, "1980'ler eşiği\n(milyon km²)", ha="center", va="top", color=INK, fontsize=10)
ax.text(2 * r1 + 0.6 + r2, -0.25, "2016-2025 Eylül ortalaması\n(milyon km²)", ha="center", va="top", color=INK, fontsize=10)
ax.set_xlim(-0.1, 2 * r1 + 0.6 + 2 * r2 + 0.1)
ax.set_ylim(-1.0, 2 * r1 + 0.1)
ax.set_aspect("equal")
ax.axis("off")
save(fig, "ice_circles.svg")

# 2) calendar: 365 squares, decade-average days below threshold filled
d80 = round(q1.loc["decade 1980-1989", "days_below"])
d20 = round(q1.loc["decade 2020-2025", "days_below"])
print("days below, 1980-1989 mean:", d80, "| 2020-2025 mean:", d20)
fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
for ax, n, lab in ((axes[0], d80, "1980-1989 ortalaması"), (axes[1], d20, "2020-2025 ortalaması")):
    w, h = grid(ax, 365, n, cols=26)
    ax.set_xlim(0, w)
    ax.set_ylim(-h, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{lab}: {n} gün (365 günden)", fontsize=10, color=INK)
save(fig, "calendar_days.svg")

# 3) waffle: r_squared of year-to-year change, as share of 100
pct = round(q2.loc["year_to_year_change", "r_squared"] * 100)
print("r_squared*100 (year_to_year_change):", pct)
fig, ax = plt.subplots(figsize=(3.6, 3.9))
w, h = grid(ax, 100, pct, cols=10)
ax.set_xlim(0, w)
ax.set_ylim(-h - 1.2, 0)
ax.set_aspect("equal")
ax.axis("off")
ax.text(w / 2, -h - 0.3, f"100 kareden {pct}'si", ha="center", va="top", fontsize=10, color=INK)
save(fig, "waffle_17.svg")

# 4) CO2 blocks: first-to-last-year CO2 rise in 10 ppm units (floor)
y0, y1 = yearly.index.min(), yearly.index.max()
dco2 = yearly.loc[y1, "co2_annual_mean"] - yearly.loc[y0, "co2_annual_mean"]
n_blocks = int(dco2 // 10)
r = q3.loc[2000]
slope = abs((r["slope_before_per10"] + r["slope_after_per10"]) / 2)  # mean of the two segment slopes
print(f"CO2 {y0}->{y1}: +{dco2:.3f} ppm -> {n_blocks} blocks")
print(f"2000 break slopes per 10 ppm: before {r['slope_before_per10']:.4f}, after {r['slope_after_per10']:.4f}, mean abs {slope:.4f}")
fig, ax = plt.subplots(figsize=(6, 2.4))
for i in range(n_blocks):
    ax.add_patch(Rectangle((i * 1.2, 0), 1.0, 1.0, color=FILL, lw=0))
ax.set_xlim(0, n_blocks * 1.2)
ax.set_ylim(-0.9, 1.1)
ax.set_aspect("equal")
ax.axis("off")
ax.text(0, -0.15, f"{n_blocks} blok: {y0} → {y1} CO₂ artışı (+{dco2:.1f} ppm)\n"
        f"her blok ≈ 10 ppm ≈ {slope:.2f} milyon km² Eylül buzu",
        ha="left", va="top", fontsize=9, color=INK)
save(fig, "co2_blocks.svg")
