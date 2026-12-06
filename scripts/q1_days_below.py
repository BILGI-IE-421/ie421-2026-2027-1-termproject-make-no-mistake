"""Question 1: how many days per year is Arctic sea ice below the 1980s September average,
and when did that start to climb?

Run from the repository root, after scripts/preprocess.py:
    python scripts/q1_days_below.py

Writes:
    data/processed/q1_days_below.csv   one row per year: days below the threshold, plus days
                                       below 6 and above 15 million km2 (used in the
                                       distribution figure)
    data/processed/q1_summary.csv      average days per decade and the straight-line trend
    visuals/q1_days_below.png          bar chart of the yearly counts with the trend line

Why we fill missing days:
    Until August 1987 the satellite measured the ice only every other day, so early
    years have about 183 values instead of 365. Counting them directly would show
    about half the real number of days. We fill each single missing day with the
    average of the day before and the day after (linear interpolation).
    The long gap from 3 Dec 1987 to 12 Jan 1988 is NOT filled; it is in winter,
    when the ice is far above the threshold, so it does not change the counts.
    scripts/q1_method_check.py tests this choice.

How we answer "when did it start to climb":
    1. Average days per decade: if the count rose from every decade to the next,
       there is no single start year.
    2. One straight line through the yearly counts (least squares). Its slope is the
       average rise in days per year (we report it per decade), with a 95% confidence
       interval and the usual t-test p-value for "is the slope different from zero".
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
VISUALS = ROOT / "visuals"

FIRST_YEAR = 1979
LAST_YEAR = 2025  # last complete year
LOW_ICE = 6.0     # million km2: the ice never went below this in the 1980s
HIGH_ICE = 15.0   # million km2: the ice spent about three months a year above this in the 1980s
DECADES = [(1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2025)]


def september_1980s_average():
    """Threshold: mean of the September monthly extents of 1980-1989 (million km²)."""
    monthly = pd.read_csv(PROCESSED / "ice_monthly.csv")
    september_1980s = monthly[(monthly["month"] == 9)
                              & (monthly["year"] >= 1980)
                              & (monthly["year"] <= 1989)]
    return september_1980s["ice_extent"].mean()


def load_filled_daily():
    """Daily extent with one row for every calendar day; single missing days filled."""
    daily = pd.read_csv(PROCESSED / "ice_daily.csv", parse_dates=["date"])
    extent = daily.set_index("date")["extent"]

    # One row for every day. Days with no measurement become NaN (empty).
    extent = extent.asfreq("D")

    # A missing day is "single" if both the day before and the day after have a value.
    missing = extent.isna()
    single_missing = missing & extent.shift(1).notna() & extent.shift(-1).notna()

    # Fill every gap by drawing a straight line between the known values ...
    filled = extent.interpolate()
    # ... but keep long gaps (two or more missing days in a row) empty.
    filled[missing & ~single_missing] = float("nan")
    return filled


def count_days_below(filled, threshold):
    """For each year: days below the threshold, days below 6 and above 15 million km²,
    and days that still have no value."""
    rows = []
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        one_year = filled[filled.index.year == year]
        rows.append({
            "year": year,
            "days_below": int((one_year < threshold).sum()),
            "days_below_6m": int((one_year < LOW_ICE).sum()),
            "days_above_15m": int((one_year > HIGH_ICE).sum()),
            "days_without_data": int(one_year.isna().sum()),
        })
    return pd.DataFrame(rows)


def summarise(table):
    """Average days per decade and the straight-line trend with its 95% interval."""
    rows = []
    for first, last in DECADES:
        part = table[(table["year"] >= first) & (table["year"] <= last)]
        rows.append({"item": f"decade {first}-{last}",
                     "days_below": part["days_below"].mean(),
                     "days_below_6m": part["days_below_6m"].mean(),
                     "days_above_15m": part["days_above_15m"].mean()})

    fit = stats.linregress(table["year"], table["days_below"])
    t_crit = stats.t.ppf(0.975, len(table) - 2)
    rows.append({"item": "trend days per decade", "days_below": 10 * fit.slope})
    rows.append({"item": "trend 95% low", "days_below": 10 * (fit.slope - t_crit * fit.stderr)})
    rows.append({"item": "trend 95% high", "days_below": 10 * (fit.slope + t_crit * fit.stderr)})
    rows.append({"item": "trend p-value", "days_below": fit.pvalue})
    return pd.DataFrame(rows), fit


def plot(table, threshold, fit):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(table["year"], table["days_below"], color="#4a90c2", label="Days below threshold")
    ax.plot(table["year"], fit.intercept + fit.slope * table["year"], color="black", linewidth=2,
            label=f"Straight-line trend: +{10 * fit.slope:.0f} days per decade")
    ax.set_xlabel("Year")
    ax.set_ylabel("Days per year")
    ax.set_title(f"Days per year with Arctic sea-ice extent below the 1980s "
                 f"September average ({threshold:.2f} million km²)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(VISUALS / "q1_days_below.png", dpi=150)
    plt.close(fig)


def main():
    VISUALS.mkdir(exist_ok=True)
    threshold = september_1980s_average()
    filled = load_filled_daily()
    table = count_days_below(filled, threshold)
    summary, fit = summarise(table)

    table.to_csv(PROCESSED / "q1_days_below.csv", index=False)
    summary.to_csv(PROCESSED / "q1_summary.csv", index=False, float_format="%.4f")
    plot(table, threshold, fit)

    print(f"Threshold (1980s September average): {threshold:.3f} million km²")
    print(table.to_string(index=False))
    print()
    print(summary.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
