"""Question 3: has September ice declined faster per 10 ppm of CO2 since 2000 than before?

Run from the repository root, after scripts/preprocess.py:
    python scripts/q3_co2_rate.py

Writes:
    data/processed/q3_co2_rate.csv   slopes, slope change and level drop for break years 1995/2000/2005
    visuals/q3_co2_rate.png          September ice against CO2 with one line per period

Data: data/processed/yearly.csv, 1979-2025.
    x = annual mean CO2 at Mauna Loa (ppm), y = mean September sea-ice extent (million km2)

Method: one straight line for the years before the break and one for the years from
the break on. We fit both lines in a single least-squares regression, so that the
difference between them can be tested directly:
    ice = a + b * x + c * after + d * x * after
    after = 1 from the break year on, 0 before; x = CO2 minus its value in the break year
    b      slope before the break (million km2 per ppm; we report it per 10 ppm)
    b + d  slope after the break
    d      change in slope   -> "faster since 2000?" asks whether d is below zero
    c      drop in level: the gap between the two lines at the break year

Steps (each one prints its numbers):
 1. Slopes of both periods with 95% confidence intervals.
 2. t-tests for the change in slope (d) and the drop in level (c).
 3. Check: repeat with the break in 1995 and in 2005, to show the answer does not
    depend on the exact year we picked in the proposal.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
VISUALS = ROOT / "visuals"

MAIN_BREAK = 2000
CHECK_BREAKS = [1995, 2000, 2005]

BLUE = "#0173b2"
ORANGE = "#de8f05"


def two_lines(years, co2, ice, break_year):
    """Fit the two-line regression for one break year and return its results."""
    after = (years >= break_year).astype(float)
    centre = co2[years == break_year][0]
    x = co2 - centre
    design = np.column_stack([np.ones(len(x)), x, after, x * after])
    coef, *_ = np.linalg.lstsq(design, ice, rcond=None)
    resid = ice - design @ coef
    dof = len(ice) - 4
    cov = (resid ** 2).sum() / dof * np.linalg.inv(design.T @ design)
    se = np.sqrt(np.diag(cov))
    a, b, c, d = coef
    t_crit = stats.t.ppf(0.975, dof)
    se_after = np.sqrt(cov[1, 1] + cov[3, 3] + 2 * cov[1, 3])  # standard error of b + d
    return dict(
        break_year=break_year, co2_at_break=centre,
        n_before=int((after == 0).sum()), n_after=int((after == 1).sum()),
        slope_before_per10=b * 10,
        slope_before_ci_low=(b - t_crit * se[1]) * 10, slope_before_ci_high=(b + t_crit * se[1]) * 10,
        slope_after_per10=(b + d) * 10,
        slope_after_ci_low=(b + d - t_crit * se_after) * 10, slope_after_ci_high=(b + d + t_crit * se_after) * 10,
        slope_change_per10=d * 10, slope_change_p=2 * stats.t.sf(abs(d / se[3]), dof),
        level_drop=c, level_drop_p=2 * stats.t.sf(abs(c / se[2]), dof),
    )


def print_result(r):
    print(f"  Break {r['break_year']} (CO2 {r['co2_at_break']:.1f} ppm; {r['n_before']} years before, {r['n_after']} after)")
    print(f"    slope before: {r['slope_before_per10']:+.2f} [{r['slope_before_ci_low']:+.2f}, {r['slope_before_ci_high']:+.2f}] million km2 per 10 ppm")
    print(f"    slope after:  {r['slope_after_per10']:+.2f} [{r['slope_after_ci_low']:+.2f}, {r['slope_after_ci_high']:+.2f}]")
    print(f"    slope change: {r['slope_change_per10']:+.2f}  p = {r['slope_change_p']:.3f}")
    print(f"    level drop:   {r['level_drop']:+.2f} million km2  p = {r['level_drop_p']:.3f}")


def main():
    yearly = pd.read_csv(PROCESSED / "yearly.csv")
    years = yearly["year"].to_numpy()
    co2 = yearly["co2_annual_mean"].to_numpy(float)
    ice = yearly["september_ice_extent"].to_numpy(float)
    print(f"Years {years.min()}-{years.max()} ({len(years)} years), CO2 {co2.min():.1f}-{co2.max():.1f} ppm\n")

    results = {b: two_lines(years, co2, ice, b) for b in CHECK_BREAKS}
    print(f"Steps 1-2 - main break year {MAIN_BREAK}:")
    print_result(results[MAIN_BREAK])
    print("\nStep 3 - other break years:")
    for b in CHECK_BREAKS:
        if b != MAIN_BREAK:
            print_result(results[b])

    pd.DataFrame(results.values()).to_csv(PROCESSED / "q3_co2_rate.csv", index=False, float_format="%.4f")
    print(f"\nSaved {PROCESSED / 'q3_co2_rate.csv'}")

    # ---------- figure ----------
    r = results[MAIN_BREAK]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for mask, colour, label, slope in [(years < MAIN_BREAK, BLUE, f"1979–{MAIN_BREAK - 1}", r["slope_before_per10"]),
                                       (years >= MAIN_BREAK, ORANGE, f"{MAIN_BREAK}–2025", r["slope_after_per10"])]:
        xs, ys = co2[mask], ice[mask]
        fit = stats.linregress(xs, ys)
        grid = np.linspace(xs.min(), xs.max(), 100)
        ax.plot(grid, fit.intercept + fit.slope * grid, color=colour, lw=2.2)
        ax.scatter(xs, ys, color=colour, s=28, edgecolor="white", linewidth=0.5, zorder=3,
                   label=f"{label}: {slope:+.2f} million km² per 10 ppm")
    ax.axvline(r["co2_at_break"], color="gray", ls=":", lw=1)
    ax.annotate(f"drop in level at {MAIN_BREAK}: {r['level_drop']:+.2f} million km²",
                xy=(r["co2_at_break"], 6.0), xytext=(r["co2_at_break"] + 4, 6.9), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="gray"))
    ax.set_xlabel("Annual mean atmospheric CO₂ at Mauna Loa (ppm)")
    ax.set_ylabel("September sea-ice extent (million km²)")
    ax.set_title(f"Question 3: same rate per 10 ppm before and after {MAIN_BREAK}, but a drop in level at the break",
                 loc="left", fontsize=11)
    ax.legend(loc="upper right", fontsize=9)
    fig.text(0.01, 0.01, "Sources: NSIDC Sea Ice Index G02135 v4; NOAA Mauna Loa CO2.", fontsize=8, color="gray")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(VISUALS / "q3_co2_rate.png", dpi=150)
    print(f"Saved {VISUALS / 'q3_co2_rate.png'}")


if __name__ == "__main__":
    main()
