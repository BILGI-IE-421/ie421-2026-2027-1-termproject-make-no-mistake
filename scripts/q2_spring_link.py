"""Question 2: is a warm Northern Hemisphere spring associated with a lower September ice minimum?

Run from the repository root, after scripts/preprocess.py:
    python scripts/q2_spring_link.py

Writes:
    data/processed/q2_spring_link.csv   one row per method (see steps 2-4)
    visuals/q2_spring_link.png          the two scatter plots behind the answer

Data: data/processed/yearly.csv, 1979-2025 (47 complete years).
    x = NH spring (March-May) temperature anomaly, deg C
    y = mean September sea-ice extent, million km2

Why not just correlate x and y? Both move steadily with time (warmer, less ice), so
any two trending series look strongly related. We therefore take the shared trend out
in two ways and report both:

 1. Raw correlation, for reference only.
 2. Detrended: fit a straight line against the year to each series and correlate what
    is left (how far each year sits above or below its own trend).
 3. Year-to-year change: correlate this year's change in spring temperature with this
    year's change in September ice (46 pairs). Differencing removes the trend too, but
    puts the weight on sudden jumps from one year to the next.
 4. Robustness: repeat step 3 without the two extreme low-ice years 2007 and 2012.
 5. Size of the effect: compare the typical year-to-year effect with the long-term
    trend of September ice.

Every r gets two p-values: a permutation test (shuffle the pairing 10,000 times and
count how often |r| is at least as large) and the classic t-test for Pearson's r.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
VISUALS = ROOT / "visuals"

N_PERMUTATIONS = 10_000
rng = np.random.default_rng(seed=421)  # fixed seed so every run gives the same numbers

BLUE = "#0173b2"
ORANGE = "#de8f05"


# ---------- small helpers ----------

def detrend(years, values):
    """Values minus their straight-line trend against the year."""
    slope, intercept = np.polyfit(years, values, 1)
    return values - (slope * years + intercept)


def permutation_p(x, y):
    """Share of shuffles with |r| at least as large as the real |r| (two-sided)."""
    r_real = abs(np.corrcoef(x, y)[0, 1])
    hits = 0
    for _ in range(N_PERMUTATIONS):
        if abs(np.corrcoef(x, rng.permutation(y))[0, 1]) >= r_real:
            hits += 1
    return (hits + 1) / (N_PERMUTATIONS + 1)


def slope_with_ci(x, y):
    """Least-squares slope of y on x with its 95% confidence interval."""
    result = stats.linregress(x, y)
    t_crit = stats.t.ppf(0.975, len(x) - 2)
    return result.slope, result.slope - t_crit * result.stderr, result.slope + t_crit * result.stderr


def describe(method, x, y, note):
    r, p_classic = stats.pearsonr(x, y)
    slope, low, high = slope_with_ci(x, y)
    row = dict(method=method, n=len(x), r=r, p_permutation=permutation_p(x, y), p_classic=p_classic,
               slope=slope, slope_ci_low=low, slope_ci_high=high, note=note)
    print(f"  {method:<28} n={len(x):>2}  r={r:+.2f}  p(perm)={row['p_permutation']:.4f}  "
          f"p(t-test)={p_classic:.4f}  slope={slope:+.2f} [{low:+.2f}, {high:+.2f}] million km2 per deg C")
    return row


def fit_band(ax, x, y, colour):
    """Straight-line fit with its 95% confidence band."""
    grid = np.linspace(x.min(), x.max(), 100)
    n = len(x)
    slope, intercept = np.polyfit(x, y, 1)
    resid = y - (slope * x + intercept)
    s = np.sqrt((resid ** 2).sum() / (n - 2))
    half = stats.t.ppf(0.975, n - 2) * s * np.sqrt(1 / n + (grid - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
    line = slope * grid + intercept
    ax.fill_between(grid, line - half, line + half, color=colour, alpha=0.18, label="95% confidence band")
    ax.plot(grid, line, color=colour, lw=2, label="Straight-line fit")


# ---------- analysis ----------

def main():
    yearly = pd.read_csv(PROCESSED / "yearly.csv")
    years = yearly["year"].to_numpy(float)
    spring = yearly["nh_spring_anomaly"].to_numpy(float)
    ice = yearly["september_ice_extent"].to_numpy(float)
    print(f"Years {int(years.min())}-{int(years.max())} ({len(years)} years)\n")

    rows = []
    print("Step 1 - raw values (shared trend still inside):")
    rows.append(describe("raw", spring, ice, "shared trend inflates this; reference only"))

    print("\nStep 2 - both series detrended:")
    spring_d, ice_d = detrend(years, spring), detrend(years, ice)
    rows.append(describe("detrended", spring_d, ice_d, "distance of each year from its own trend"))

    print("\nStep 3 - year-to-year changes:")
    spring_c, ice_c = np.diff(spring), np.diff(ice)
    change_years = years[1:]
    rows.append(describe("year_to_year_change", spring_c, ice_c, "this year minus last year"))

    print("\nStep 4 - year-to-year changes without 2007 and 2012:")
    keep = ~np.isin(change_years, [2007, 2012]) & ~np.isin(change_years - 1, [2007, 2012])
    rows.append(describe("change_without_2007_2012", spring_c[keep], ice_c[keep],
                         "drops every change that starts or ends in 2007 or 2012"))

    print("\nStep 5 - size of the effect:")
    trend_per_decade = np.polyfit(years, ice, 1)[0] * 10
    typical_spring_change = spring_c.std(ddof=1)
    effect = rows[2]["slope"] * typical_spring_change
    print(f"  September ice trend: {trend_per_decade:+.2f} million km2 per decade")
    print(f"  Typical year-to-year change in spring temperature (1 SD): {typical_spring_change:.2f} deg C")
    print(f"  Matching change in September ice: {effect:+.2f} million km2 "
          f"({abs(effect) / abs(trend_per_decade) * 100:.0f}% of one decade of trend)")
    print(f"  Typical year-to-year change in September ice (1 SD): {ice_c.std(ddof=1):.2f} million km2; "
          f"spring explains r^2 = {rows[2]['r'] ** 2:.0%} of it")

    table = pd.DataFrame(rows)
    table.to_csv(PROCESSED / "q2_spring_link.csv", index=False, float_format="%.4f")
    print(f"\nSaved {PROCESSED / 'q2_spring_link.csv'}")

    # ---------- figure ----------
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2))
    panels = [
        (axes[0], spring_d, ice_d, rows[1], "Distance from trend",
         "Spring temperature, distance from its trend (°C)", "September ice, distance from its trend (million km²)"),
        (axes[1], spring_c, ice_c, rows[2], "Change from the year before",
         "Change in spring temperature (°C)", "Change in September ice (million km²)"),
    ]
    for ax, x, y, row, title, xlabel, ylabel in panels:
        fit_band(ax, x, y, BLUE)
        ax.scatter(x, y, s=26, color=BLUE, edgecolor="white", linewidth=0.5, zorder=3)
        ax.axhline(0, color="gray", lw=0.8, ls=":")
        ax.axvline(0, color="gray", lw=0.8, ls=":")
        ax.set_title(title, loc="left")
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.text(0.97, 0.95, f"r = {row['r']:.2f}\np = {row['p_permutation']:.3f}", transform=ax.transAxes,
                ha="right", va="top", bbox=dict(boxstyle="round", fc="white", ec=ORANGE))
        ax.legend(loc="lower left", fontsize=8, frameon=False)
    fig.suptitle("Question 2: spring temperature vs September sea ice, with the shared trend removed two ways",
                 x=0.01, ha="left")
    fig.text(0.01, 0.01, "Sources: NSIDC Sea Ice Index G02135 v4; NASA GISTEMP v4. 1979–2025. "
             "p = permutation test, 10,000 shuffles.", fontsize=8, color="gray")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(VISUALS / "q2_spring_link.png", dpi=150)
    print(f"Saved {VISUALS / 'q2_spring_link.png'}")


if __name__ == "__main__":
    main()
