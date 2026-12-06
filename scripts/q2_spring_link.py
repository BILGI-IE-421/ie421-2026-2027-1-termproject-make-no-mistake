"""Question 2: is a warm Northern Hemisphere spring associated with a lower September ice minimum?

Run from the repository root, after scripts/preprocess.py:
    python scripts/q2_spring_link.py

Writes:
    data/processed/q2_spring_link.csv   one row per step (see below)
    visuals/q2_spring_link.png          scatter plot of the year-to-year changes

Data: data/processed/yearly.csv, 1979-2025 (47 complete years).
    x = NH spring (March-May) temperature anomaly, deg C
    y = mean September sea-ice extent, million km2

Why not just correlate x and y? Both move steadily with time (warmer, less ice), so
any two series that trend over time look strongly related. We take the shared trend
out by comparing each year with the year before:

 1. Raw correlation, for reference only (the shared trend is still inside).
 2. Year-to-year change: correlate this year's change in spring temperature with this
    year's change in September ice (46 pairs). A slow, steady trend changes both series
    by about the same small amount every year, so it mostly cancels out.
 3. Check: repeat step 2 without the two extreme low-ice years 2007 and 2012.
 4. Size of the effect: r squared is the share of the year-to-year swings in September
    ice that goes together with spring temperature.

Each r comes with the usual t-test p-value for Pearson's correlation, and each slope
with its 95% confidence interval.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
VISUALS = ROOT / "visuals"

BLUE = "#0173b2"
ORANGE = "#de8f05"


def describe(step, x, y, note):
    """Pearson r with its t-test p-value, and the least-squares slope with a 95% interval."""
    fit = stats.linregress(x, y)
    t_crit = stats.t.ppf(0.975, len(x) - 2)
    row = dict(step=step, n=len(x), r=fit.rvalue, r_squared=fit.rvalue ** 2, p_value=fit.pvalue,
               slope=fit.slope, slope_ci_low=fit.slope - t_crit * fit.stderr,
               slope_ci_high=fit.slope + t_crit * fit.stderr, note=note)
    print(f"  {step:<26} n={len(x):>2}  r={fit.rvalue:+.2f}  r2={fit.rvalue ** 2:.2f}  p={fit.pvalue:.4f}  "
          f"slope={fit.slope:+.2f} [{row['slope_ci_low']:+.2f}, {row['slope_ci_high']:+.2f}] million km2 per deg C")
    return row


def main():
    yearly = pd.read_csv(PROCESSED / "yearly.csv")
    years = yearly["year"].to_numpy(float)
    spring = yearly["nh_spring_anomaly"].to_numpy(float)
    ice = yearly["september_ice_extent"].to_numpy(float)
    print(f"Years {int(years.min())}-{int(years.max())} ({len(years)} years)\n")

    rows = []
    print("Step 1 - raw values (shared trend still inside):")
    rows.append(describe("raw", spring, ice, "shared trend inflates this; reference only"))

    print("\nStep 2 - year-to-year changes:")
    spring_c, ice_c = np.diff(spring), np.diff(ice)
    change_years = years[1:]
    rows.append(describe("year_to_year_change", spring_c, ice_c, "this year minus last year"))

    print("\nStep 3 - year-to-year changes without 2007 and 2012:")
    keep = ~np.isin(change_years, [2007, 2012]) & ~np.isin(change_years - 1, [2007, 2012])
    rows.append(describe("change_without_2007_2012", spring_c[keep], ice_c[keep],
                         "drops every change that starts or ends in 2007 or 2012"))

    print(f"\nStep 4 - size of the effect: spring goes together with r2 = {rows[1]['r_squared']:.0%} "
          f"of the year-to-year swings in September ice")

    table = pd.DataFrame(rows)
    table.to_csv(PROCESSED / "q2_spring_link.csv", index=False, float_format="%.4f")
    print(f"\nSaved {PROCESSED / 'q2_spring_link.csv'}")

    # ---------- figure: the year-to-year changes ----------
    fig, ax = plt.subplots(figsize=(7, 5.2))
    fit = stats.linregress(spring_c, ice_c)
    grid = np.linspace(spring_c.min(), spring_c.max(), 100)
    ax.plot(grid, fit.intercept + fit.slope * grid, color=BLUE, lw=2, label="Straight-line fit")
    ax.scatter(spring_c, ice_c, s=26, color=BLUE, edgecolor="white", linewidth=0.5, zorder=3)
    ax.axhline(0, color="gray", lw=0.8, ls=":")
    ax.axvline(0, color="gray", lw=0.8, ls=":")
    ax.set_xlabel("Change in spring temperature from the year before (°C)")
    ax.set_ylabel("Change in September ice (million km²)")
    ax.set_title("Question 2: a spring warmer than last year goes with less September ice", loc="left", fontsize=10)
    ax.text(0.97, 0.95, f"r = {rows[1]['r']:.2f}\np = {rows[1]['p_value']:.3f}", transform=ax.transAxes,
            ha="right", va="top", bbox=dict(boxstyle="round", fc="white", ec=ORANGE))
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    fig.text(0.01, 0.01, "Sources: NSIDC Sea Ice Index G02135 v4; NASA GISTEMP v4. 1979–2025.",
             fontsize=8, color="gray")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(VISUALS / "q2_spring_link.png", dpi=150)
    print(f"Saved {VISUALS / 'q2_spring_link.png'}")


if __name__ == "__main__":
    main()
