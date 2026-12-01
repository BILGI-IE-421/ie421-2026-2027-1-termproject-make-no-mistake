"""Question 3: has September ice declined faster per 10 ppm of CO2 since 2000 than before?

Run from the repository root, after scripts/preprocess.py:
    python scripts/q3_co2_rate.py

Writes:
    data/processed/q3_co2_rate.csv        slopes, slope change and level jump for break years 1995/2000/2005
    data/processed/q3_break_search.csv    BIC of the two-line model for every break year 1990-2010
    visuals/q3_co2_rate.png               September ice against CO2 with one line per period

Data: data/processed/yearly.csv, 1979-2025.
    x = annual mean CO2 at Mauna Loa (ppm), y = mean September sea-ice extent (million km2)

Model (one regression for both periods, x centred on the CO2 level of the break year):
    ice = a + b * x + c * after + d * x * after          after = 1 from the break year on
    b      slope before the break (million km2 per ppm; we report per 10 ppm)
    b + d  slope after the break
    d      change in slope   -> "faster since 2000?" is the question whether d < 0
    c      jump in level at the break (difference between the two lines at the break)

Steps (each one prints its numbers):
 1. Slopes for each period with 95% intervals.
 2. Test d and c: classic t-test from the regression, plus a bootstrap 95% interval
    (resample the years inside each period 10,000 times and refit).
 3. Compare four models with BIC (lower = better): one line; one slope with a jump;
    two slopes without a jump at the break (bend); two slopes with a jump.
 4. Repeat steps 1-2 with the break in 1995 and 2005.
 5. Let the data choose the break year: BIC of the two-slopes-with-jump model for every
    break year from 1990 to 2010.
 6. Residual autocorrelation: if neighbouring years are similar, the p-values above are
    too optimistic; we print the lag-1 autocorrelation so the reader can judge.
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
SEARCH_BREAKS = range(1990, 2011)
N_BOOTSTRAP = 10_000
rng = np.random.default_rng(seed=421)  # fixed seed so every run gives the same numbers

BLUE = "#0173b2"
ORANGE = "#de8f05"


# ---------- small helpers ----------

def ols(design, y):
    """Least squares. Returns coefficients, their standard errors and the sum of squared errors."""
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    resid = y - design @ coef
    sse = (resid ** 2).sum()
    dof = len(y) - design.shape[1]
    cov = sse / dof * np.linalg.inv(design.T @ design)
    return coef, np.sqrt(np.diag(cov)), sse, resid


def bic(sse, n_params, n):
    return n * np.log(sse / n) + n_params * np.log(n)


def design_matrix(co2, after, kind):
    """kind: 'line', 'jump', 'bend', 'two_lines'. co2 must already be centred on the break."""
    ones = np.ones(len(co2))
    columns = {"line": [ones, co2],
               "jump": [ones, co2, after],
               "bend": [ones, co2, co2 * after],
               "two_lines": [ones, co2, after, co2 * after]}[kind]
    return np.column_stack(columns)


def two_lines(years, co2, ice, break_year):
    """Fit the full model for one break year. Returns a dict of results."""
    after = (years >= break_year).astype(float)
    centre = co2[years == break_year][0]
    x = co2 - centre
    coef, se, sse, resid = ols(design_matrix(x, after, "two_lines"), ice)
    dof = len(ice) - 4
    a, b, c, d = coef
    p_d = 2 * stats.t.sf(abs(d / se[3]), dof)
    p_c = 2 * stats.t.sf(abs(c / se[2]), dof)

    # bootstrap: resample years inside each period, refit, keep slope change and jump
    before_idx, after_idx = np.where(after == 0)[0], np.where(after == 1)[0]
    boot_d, boot_c = np.empty(N_BOOTSTRAP), np.empty(N_BOOTSTRAP)
    for i in range(N_BOOTSTRAP):
        idx = np.concatenate([rng.choice(before_idx, len(before_idx)), rng.choice(after_idx, len(after_idx))])
        bc, *_ = np.linalg.lstsq(design_matrix(x[idx], after[idx], "two_lines"), ice[idx], rcond=None)
        boot_c[i], boot_d[i] = bc[2], bc[3]

    t_crit = stats.t.ppf(0.975, dof)
    # slope after the break and its standard error (b + d)
    cov_bd = np.linalg.inv(design_matrix(x, after, "two_lines").T @ design_matrix(x, after, "two_lines")) * sse / dof
    se_after = np.sqrt(cov_bd[1, 1] + cov_bd[3, 3] + 2 * cov_bd[1, 3])
    return dict(
        break_year=break_year, co2_at_break=centre,
        n_before=len(before_idx), n_after=len(after_idx),
        slope_before_per10=b * 10, slope_before_ci_low=(b - t_crit * se[1]) * 10, slope_before_ci_high=(b + t_crit * se[1]) * 10,
        slope_after_per10=(b + d) * 10, slope_after_ci_low=(b + d - t_crit * se_after) * 10,
        slope_after_ci_high=(b + d + t_crit * se_after) * 10,
        slope_change_per10=d * 10, slope_change_p_ttest=p_d,
        slope_change_boot_low=np.percentile(boot_d, 2.5) * 10, slope_change_boot_high=np.percentile(boot_d, 97.5) * 10,
        jump_at_break=c, jump_p_ttest=p_c,
        jump_boot_low=np.percentile(boot_c, 2.5), jump_boot_high=np.percentile(boot_c, 97.5),
        resid_lag1_autocorr=np.corrcoef(resid[:-1], resid[1:])[0, 1],
    )


def print_result(r):
    print(f"  Break {r['break_year']} (CO2 {r['co2_at_break']:.1f} ppm; {r['n_before']} years before, {r['n_after']} after)")
    print(f"    slope before: {r['slope_before_per10']:+.2f} [{r['slope_before_ci_low']:+.2f}, {r['slope_before_ci_high']:+.2f}] million km2 per 10 ppm")
    print(f"    slope after:  {r['slope_after_per10']:+.2f} [{r['slope_after_ci_low']:+.2f}, {r['slope_after_ci_high']:+.2f}]")
    print(f"    slope change: {r['slope_change_per10']:+.2f}  p(t-test)={r['slope_change_p_ttest']:.3f}  "
          f"bootstrap 95% [{r['slope_change_boot_low']:+.2f}, {r['slope_change_boot_high']:+.2f}]")
    print(f"    level jump:   {r['jump_at_break']:+.2f} million km2  p(t-test)={r['jump_p_ttest']:.3f}  "
          f"bootstrap 95% [{r['jump_boot_low']:+.2f}, {r['jump_boot_high']:+.2f}]")


# ---------- analysis ----------

def main():
    yearly = pd.read_csv(PROCESSED / "yearly.csv")
    years = yearly["year"].to_numpy()
    co2 = yearly["co2_annual_mean"].to_numpy(float)
    ice = yearly["september_ice_extent"].to_numpy(float)
    n = len(years)
    print(f"Years {years.min()}-{years.max()} ({n} years), CO2 {co2.min():.1f}-{co2.max():.1f} ppm\n")

    print(f"Steps 1-2 - main break year {MAIN_BREAK}:")
    results = {b: two_lines(years, co2, ice, b) for b in CHECK_BREAKS}
    print_result(results[MAIN_BREAK])

    print(f"\nStep 3 - which model fits best (break {MAIN_BREAK}, lower BIC = better):")
    after = (years >= MAIN_BREAK).astype(float)
    x = co2 - co2[years == MAIN_BREAK][0]
    n_params = {"line": 2, "jump": 3, "bend": 3, "two_lines": 4}
    model_bic = {}
    for kind, k in n_params.items():
        _, _, sse, _ = ols(design_matrix(x, after, kind), ice)
        model_bic[kind] = bic(sse, k, n)
        print(f"  {kind:<10} BIC {model_bic[kind]:7.2f}")
    best_model = min(model_bic, key=model_bic.get)
    print(f"  best: {best_model} (a difference of 2 or more counts as real support)")

    print("\nStep 4 - other break years:")
    for b in CHECK_BREAKS:
        if b != MAIN_BREAK:
            print_result(results[b])

    print("\nStep 5 - break year chosen by the data (two lines with a jump):")
    search = []
    for b in SEARCH_BREAKS:
        a_ = (years >= b).astype(float)
        xb = co2 - co2[years == b][0]
        coef, _, sse, _ = ols(design_matrix(xb, a_, "two_lines"), ice)
        search.append(dict(break_year=b, bic=bic(sse, 4, n), slope_before_per10=coef[1] * 10,
                           slope_after_per10=(coef[1] + coef[3]) * 10, jump=coef[2]))
    search = pd.DataFrame(search)
    best = search.loc[search["bic"].idxmin()]
    print(f"  best break year {int(best['break_year'])}: BIC {best['bic']:.2f}, slopes {best['slope_before_per10']:+.2f} -> "
          f"{best['slope_after_per10']:+.2f} per 10 ppm, jump {best['jump']:+.2f}")
    print(f"  BIC of one straight line for comparison: {model_bic['line']:.2f}")

    print("\nStep 6 - lag-1 autocorrelation of the residuals:")
    print(f"  {results[MAIN_BREAK]['resid_lag1_autocorr']:+.2f} (near 0 = years behave independently)")

    pd.DataFrame(results.values()).to_csv(PROCESSED / "q3_co2_rate.csv", index=False, float_format="%.4f")
    search.to_csv(PROCESSED / "q3_break_search.csv", index=False, float_format="%.4f")
    print(f"\nSaved {PROCESSED / 'q3_co2_rate.csv'} and {PROCESSED / 'q3_break_search.csv'}")

    # ---------- figure ----------
    r = results[MAIN_BREAK]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for mask, colour, label, slope in [(years < MAIN_BREAK, BLUE, f"1979–{MAIN_BREAK - 1}", r["slope_before_per10"]),
                                       (years >= MAIN_BREAK, ORANGE, f"{MAIN_BREAK}–2025", r["slope_after_per10"])]:
        xs, ys = co2[mask], ice[mask]
        res = stats.linregress(xs, ys)
        grid = np.linspace(xs.min(), xs.max(), 100)
        k = len(xs)
        s = np.sqrt(((ys - (res.intercept + res.slope * xs)) ** 2).sum() / (k - 2))
        half = stats.t.ppf(0.975, k - 2) * s * np.sqrt(1 / k + (grid - xs.mean()) ** 2 / ((xs - xs.mean()) ** 2).sum())
        line = res.intercept + res.slope * grid
        ax.fill_between(grid, line - half, line + half, color=colour, alpha=0.2)
        ax.plot(grid, line, color=colour, lw=2.2)
        ax.scatter(xs, ys, color=colour, s=28, edgecolor="white", linewidth=0.5, zorder=3,
                   label=f"{label}: {slope:+.2f} million km² per 10 ppm")
    ax.axvline(r["co2_at_break"], color="gray", ls=":", lw=1)
    ax.annotate(f"level jump at {MAIN_BREAK}: {r['jump_at_break']:+.2f} million km²",
                xy=(r["co2_at_break"], 6.0), xytext=(r["co2_at_break"] + 4, 6.9), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="gray"))
    ax.set_xlabel("Annual mean atmospheric CO₂ at Mauna Loa (ppm)")
    ax.set_ylabel("September sea-ice extent (million km²)")
    ax.set_title(f"Question 3: same rate per 10 ppm before and after {MAIN_BREAK}, but a drop in level at the break",
                 loc="left", fontsize=11)
    ax.legend(loc="upper right", fontsize=9)
    fig.text(0.01, 0.01, "Sources: NSIDC Sea Ice Index G02135 v4; NOAA Mauna Loa CO2. Shaded: 95% confidence band.",
             fontsize=8, color="gray")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(VISUALS / "q3_co2_rate.png", dpi=150)
    print(f"Saved {VISUALS / 'q3_co2_rate.png'}")


if __name__ == "__main__":
    main()
