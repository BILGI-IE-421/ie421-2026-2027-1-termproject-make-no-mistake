"""The six course figures: one drawing function per figure.

The website (index.html) shows the light versions made by scripts/story_figures.py, which imports this
file and calls these functions; run that script. Running this file on its own draws the same figures in
our first, dark "polar night" style and writes them over the website versions in visuals/:
    python scripts/figures.py

Writes to visuals/ (one file per figure type the course asks for):
    fig_why_1979.png            trend over time: NH temperature since 1880 and CO2 since 1959,
                                with our 1979-2025 window marked
    fig_daily_distribution.png  distribution: daily ice extent in 1980-1989 vs 2016-2025, with the
                                6 and 15 million km2 cut-offs
    fig_monthly_loss.png        comparison across categories: each month, 1980s vs 2016-2025
    fig_relationships.png       relationship: question 2 (spring temperature) and question 3 (CO2)
    fig_you_draw_it.html        interactive (plotly): the reader draws September ice after 1999, then reveals the real line
    fig_cycle_animation.gif     advanced (animation): the yearly cycle drawn year by year

Rules we follow for every static figure: a title that states the finding, labels with
units, bars and areas that start at zero, a colour-blind-safe pair of colours (light blue
and orange), 95% confidence bands where we fit a line, and a source caption.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import LinearSegmentedColormap
from scipy import stats

from q1_days_below import HIGH_ICE, LOW_ICE, load_filled_daily, september_1980s_average

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
VISUALS = ROOT / "visuals"

# Site colours ("polar night"). Light blue and orange stay apart for colour-blind readers.
NIGHT = "#0b1829"   # background, close to the page
TEXT = "#e9f2f8"
DIM = "#9fb4c6"
GRID = "#22384f"
ICE = "#8ecae6"     # older period / ice
EMBER = "#f4a259"   # recent period / warming

EARLY = (1980, 1989, "1980–1989")
RECENT = (2016, 2025, "2016–2025")
SOURCE_ICE = "Source: NSIDC Sea Ice Index G02135 v4 (daily Arctic sea-ice extent). Figure: team make-no-mistake."
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH_STARTS = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]  # day of year

plt.rcParams.update({
    "figure.facecolor": NIGHT, "axes.facecolor": NIGHT, "savefig.facecolor": NIGHT,
    "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": DIM, "ytick.color": DIM,
    "axes.edgecolor": GRID, "font.family": ["Georgia", "DejaVu Serif"], "font.size": 11,   # same font as the website; DejaVu Serif fills missing signs (₂, →)
    "axes.spines.top": False, "axes.spines.right": False,
})


def minus(text):
    """Use a real minus sign (−) instead of a hyphen in numbers shown on the figures."""
    return text.replace("-", "−")


def finish(fig, title, source, rect_top=0.94):
    """Title that states the finding, source caption at the bottom."""
    fig.suptitle(title, x=0.01, ha="left", fontsize=14, fontweight="bold", color=TEXT)
    fig.text(0.01, 0.012, source, fontsize=8, color=DIM)
    fig.tight_layout(rect=(0, 0.035, 1, rect_top))


def line_with_band(ax, x, y, colour):
    """Least-squares line with its 95% confidence band."""
    n = len(x)
    fit = stats.linregress(x, y)
    s = np.sqrt(((y - fit.intercept - fit.slope * x) ** 2).sum() / (n - 2))
    grid = np.linspace(x.min(), x.max(), 100)
    half = stats.t.ppf(0.975, n - 2) * s * np.sqrt(1 / n + (grid - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
    line = fit.intercept + fit.slope * grid
    ax.fill_between(grid, line - half, line + half, color=colour, alpha=0.16, lw=0)
    ax.plot(grid, line, color=colour, lw=2.2)


# ---------------------------------------------------------------- trend over time: why 1979
def figure_why_1979():
    """Long records of temperature (from 1880) and CO2 (from 1959) with our 1979-2025 window marked.

    Reads the raw downloads (data/raw/, made by download_data.py) because the processed
    tables start in 1979, the first full year of daily satellite ice data.
    """
    raw = ROOT / "data" / "raw"
    temp = pd.read_csv(raw / "gistemp_nh_monthly.csv", skiprows=1, na_values="***")[["Year", "J-D"]].dropna()
    temp = temp[temp["Year"] <= 2025]
    co2 = pd.read_csv(raw / "noaa_co2_monthly.csv", comment="#")
    co2 = co2[(co2["year"] >= 1959) & (co2["year"] <= 2025)].groupby("year")["average"].mean()

    def decade_trend(a, b):
        part = temp[temp["Year"].between(a, b)]
        return np.polyfit(part["Year"], part["J-D"], 1)[0] * 10

    before, after = decade_trend(1880, 1978), decade_trend(1979, 2025)
    share_after = (co2[2025] - co2[1979]) / (co2[2025] - co2[1959]) * 100

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7.2), sharex=True)
    for ax in (ax1, ax2):
        ax.axvspan(1979, 2025.5, color=ICE, alpha=0.08, lw=0)
        ax.axvline(1979, color=ICE, lw=1.3, ls=(0, (4, 4)))
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    ax1.axhline(0, color=DIM, lw=0.8)
    ax1.plot(temp["Year"], temp["J-D"], color=EMBER, lw=1.8)
    ax1.set_ylabel("NH temperature anomaly (°C)\nvs 1951–1980")
    ax1.text(1883, 1.45, f"1880–1978: +{before:.2f} °C per decade", fontsize=11, color=DIM)
    ax1.text(1883, 1.18, f"1979–2025: +{after:.2f} °C per decade", fontsize=11, color=EMBER, fontweight="bold")
    ax1.text(1980.5, -0.55, "daily satellite sea-ice\nrecord starts (late 1978)", fontsize=10, color=ICE)
    ax2.plot(co2.index, co2.values, color=TEXT, lw=2)
    ax2.set_ylabel("CO₂ at Mauna Loa (ppm)")
    ax2.set_xlabel("Year")
    ax2.text(1883, co2.max() - 18, f"{co2[1959]:.0f} ppm in 1959 → {co2[1979]:.0f} in 1979 → {co2[2025]:.0f} in 2025:\n"
             f"{share_after:.0f}% of the rise since 1959 came after 1979", fontsize=11, color=TEXT)
    ax2.set_xlim(1880, 2026)
    finish(fig, "Our window, 1979–2025, holds most of the warming and most of the CO₂ rise",
           "Sources: NASA GISTEMP v4 (Northern Hemisphere, annual mean); NOAA Mauna Loa CO2 (annual mean). "
           "Shaded: the years we analyse. Figure: team make-no-mistake.")
    fig.savefig(VISUALS / "fig_why_1979.png", dpi=150)
    plt.close(fig)
    return before, after, share_after


# ---------------------------------------------------------------- distribution: 6 and 15 million km2
def figure_daily_distribution():
    daily = load_filled_daily().dropna()
    bins = np.arange(3.5, 17.01, 0.25)
    fig, ax = plt.subplots(figsize=(11, 5.8))
    ax.axvspan(bins[0], LOW_ICE, color=EMBER, alpha=0.08, lw=0)
    ax.axvspan(HIGH_ICE, bins[-1], color=ICE, alpha=0.08, lw=0)
    counts = {}
    for (first, last, label), colour in [(EARLY, ICE), (RECENT, EMBER)]:
        part = daily[(daily.index.year >= first) & (daily.index.year <= last)]
        n_years = last - first + 1
        heights, _ = np.histogram(part, bins=bins)
        ax.stairs(heights / n_years, bins, color=colour, lw=2.2)
        ax.stairs(heights / n_years, bins, color=colour, alpha=0.13, fill=True)
        ax.plot([], [], color=colour, lw=6, alpha=0.7, label=label)
        counts[label] = ((part < LOW_ICE).sum() / n_years, (part > HIGH_ICE).sum() / n_years)
    for x in (LOW_ICE, HIGH_ICE):
        ax.axvline(x, color=TEXT, ls=(0, (4, 4)), lw=1.2, alpha=0.8)
    (below_early, above_early), (below_recent, above_recent) = counts[EARLY[2]], counts[RECENT[2]]
    ax.text(LOW_ICE - 0.12, 25.6, f"Below {LOW_ICE:.0f} million km²", ha="right", color=EMBER, fontsize=12,
            fontweight="bold")
    ax.text(LOW_ICE - 0.12, 24.2, f"{below_early:.0f} → {below_recent:.0f} days a year", ha="right", fontsize=12)
    ax.text(HIGH_ICE + 0.12, 25.6, f"Above {HIGH_ICE:.0f} million km²", ha="left", color=ICE, fontsize=12,
            fontweight="bold")
    ax.text(HIGH_ICE + 0.12, 24.2, f"{above_early:.0f} → {above_recent:.0f} day a year", ha="left", fontsize=12)
    ax.set_xlim(bins[0], bins[-1])
    ax.set_ylim(0, 27)
    ax.set_xlabel("Daily Arctic sea-ice extent (million km²)")
    ax.set_ylabel("Days per year in each 0.25 million km² band")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", frameon=False, ncol=2, bbox_to_anchor=(0.5, 1.02))
    finish(fig, "Days above 15 million km² have all but vanished; days below 6 now fill two summer months",
           SOURCE_ICE + " Single missing days before Aug 1987 filled as in q1_days_below.py.", rect_top=0.95)
    fig.savefig(VISUALS / "fig_daily_distribution.png", dpi=150)
    plt.close(fig)
    return counts


# ---------------------------------------------------------------- comparison across categories: months
def figure_monthly_loss():
    monthly = pd.read_csv(PROCESSED / "monthly_joined.csv")
    monthly = monthly[monthly["n_days"] >= 10]  # Dec 1987 / Jan 1988 rest on a few days only
    width = 0.36
    fig, ax = plt.subplots(figsize=(11, 5.8))
    means = {}
    for k, ((first, last, label), colour) in enumerate([(EARLY, ICE), (RECENT, EMBER)]):
        part = monthly[monthly["year"].between(first, last)]
        data = [part.loc[part["month"] == m, "ice_extent"].to_numpy() for m in range(1, 13)]
        means[label] = np.array([d.mean() for d in data])
        boxes = ax.boxplot(data, positions=np.arange(1, 13) + (k - 0.5) * width, widths=width * 0.9,
                           patch_artist=True, medianprops=dict(color=NIGHT, lw=1.6),
                           whiskerprops=dict(color=colour), capprops=dict(color=colour),
                           flierprops=dict(marker="o", markersize=3, markerfacecolor=colour, markeredgecolor=colour))
        for patch in boxes["boxes"]:
            patch.set_facecolor(colour)
            patch.set_edgecolor(colour)
            patch.set_alpha(0.9)
        ax.plot([], [], color=colour, lw=8, alpha=0.9, label=f"{label} (one value per year)")
    change = (means[RECENT[2]] / means[EARLY[2]] - 1) * 100
    for m in range(12):
        big = change[m] <= -20
        ax.text(m + 1, means[EARLY[2]][m] + 1.0, minus(f"{change[m]:.0f}%"), ha="center", fontsize=10,
                color=EMBER if big else DIM, fontweight="bold" if big else "normal")
    ax.set_xticks(range(1, 13), MONTHS)
    ax.set_ylim(0, 18)
    ax.set_xlabel("Month")
    ax.set_ylabel("Monthly mean sea-ice extent (million km²)")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="lower left", frameon=False)
    finish(fig, minus(f"Every month lost ice, but late summer lost the most: September {change[8]:.0f}%, "
                 f"March {change[2]:.0f}%"),
           SOURCE_ICE + " Boxes: middle 50% of the 10 years, line = median. Percent = change of the mean.")
    fig.savefig(VISUALS / "fig_monthly_loss.png", dpi=150)
    plt.close(fig)
    return change


# ---------------------------------------------------------------- relationship: questions 2 and 3
def figure_relationships():
    yearly = pd.read_csv(PROCESSED / "yearly.csv")
    q2 = pd.read_csv(PROCESSED / "q2_spring_link.csv").set_index("step").loc["year_to_year_change"]
    q3 = pd.read_csv(PROCESSED / "q3_co2_rate.csv").set_index("break_year").loc[2000]
    years = yearly["year"].to_numpy()
    spring = yearly["nh_spring_anomaly"].to_numpy(float)
    ice = yearly["september_ice_extent"].to_numpy(float)
    co2 = yearly["co2_annual_mean"].to_numpy(float)

    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw=dict(width_ratios=[1, 1.25]))

    # question 2: year-to-year changes
    x, y = np.diff(spring), np.diff(ice)
    line_with_band(left, x, y, ICE)
    left.scatter(x, y, s=30, color=ICE, edgecolor=NIGHT, linewidth=0.6, zorder=3)
    left.axhline(0, color=DIM, lw=0.8, ls=":")
    left.axvline(0, color=DIM, lw=0.8, ls=":")
    left.set_title("Question 2 · spring vs September, change from the year before", loc="left", fontsize=11,
                   color=DIM)
    left.set_xlabel("Change in spring (Mar–May) temperature (°C)")
    left.set_ylabel("Change in September ice (million km²)")
    left.text(0.97, 0.96, minus(f"r = {q2['r']:.2f}, p = {q2['p_value']:.3f}") +
              f"\nspring goes with {q2['r_squared']:.0%}\nof the year-to-year swings", transform=left.transAxes, ha="right", va="top", fontsize=10.5,
              bbox=dict(boxstyle="round", fc=NIGHT, ec=EMBER))

    # question 3: ice against CO2, one line before and one after 2000
    for mask, colour, label, slope, low, high in [
            (years < 2000, ICE, "1979–1999", q3["slope_before_per10"], q3["slope_before_ci_low"],
             q3["slope_before_ci_high"]),
            (years >= 2000, EMBER, "2000–2025", q3["slope_after_per10"], q3["slope_after_ci_low"],
             q3["slope_after_ci_high"])]:
        line_with_band(right, co2[mask], ice[mask], colour)
        right.scatter(co2[mask], ice[mask], s=30, color=colour, edgecolor=NIGHT, linewidth=0.6, zorder=3,
                      label=label + minus(f": {slope:+.2f} (95%: {low:+.2f} to {high:+.2f})"))
    right.axvline(q3["co2_at_break"], color=DIM, ls=":", lw=1)
    right.annotate(minus(f"drop in level at 2000:\n{q3['level_drop']:+.2f} million km² (p = {q3['level_drop_p']:.2f})"),
                   xy=(q3["co2_at_break"], 6.15), xytext=(q3["co2_at_break"] + 6, 7.1), fontsize=10, color=TEXT,
                   arrowprops=dict(arrowstyle="->", color=DIM))
    for year in (2007, 2012):
        k = np.where(years == year)[0][0]
        right.annotate(str(year), (co2[k], ice[k]), xytext=(6, -12), textcoords="offset points", fontsize=9,
                       color=DIM)
    right.set_title("Question 3 · September ice vs CO₂, before and after 2000", loc="left", fontsize=11,
                    color=DIM)
    right.set_xlabel("Annual mean CO₂ at Mauna Loa (ppm)")
    right.set_ylabel("September sea-ice extent (million km²)")
    right.legend(loc="lower left", fontsize=9.5, frameon=False,
                 title=f"million km² per 10 ppm; slope change p = {q3['slope_change_p']:.2f}", title_fontsize=9.5)
    for ax in (left, right):
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    finish(fig, "Spring warmth nudges each year's ice a little; CO₂ goes with a steady loss of about 0.3 million km² "
                "per 10 ppm",
           "Sources: NSIDC Sea Ice Index G02135 v4; NASA GISTEMP v4 (NH spring anomaly); NOAA Mauna Loa CO2. "
           "1979–2025. Shaded: 95% confidence band of each line. Figure: team make-no-mistake.")
    fig.savefig(VISUALS / "fig_relationships.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- interactive: you draw it
def figure_you_draw_it():
    """Interactive (plotly): the reader draws September ice after 1999, then reveals the real line.

    The drag mode is plotly's "draw an open path", so dragging the mouse or a finger on the chart
    draws a line (only the latest line is kept); one button shows the real 2000-2025 values and the
    reader's score, the other clears the drawing and hides them again.
    """
    yearly = pd.read_csv(PROCESSED / "yearly.csv")
    years = yearly["year"].to_numpy()
    ice = yearly["september_ice_extent"].to_numpy(float)
    known = years <= 1999
    truth = years >= 1999                              # starts at 1999 so the two lines join
    low_year = int(years[np.argmin(ice)])
    v1999, v2025, v_low = ice[years == 1999][0], ice[years == 2025][0], ice.min()
    hover = "%{x}: %{y:.2f} million km²<extra></extra>"

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years[known], y=ice[known], mode="lines+markers", name="1979–1999",
                             line=dict(color=ICE, width=3), marker=dict(size=6), hovertemplate=hover))
    fig.add_trace(go.Scatter(x=years[truth], y=ice[truth], mode="lines+markers", name="What happened",
                             line=dict(color=EMBER, width=3), marker=dict(size=6), hovertemplate=hover,
                             visible=False))

    zone = dict(type="rect", xref="x", yref="paper", x0=1999.5, x1=2025.5, y0=0, y1=1,
                fillcolor="rgba(142,202,230,0.07)", line=dict(width=0), layer="below")

    def label(x, y, text, colour, ax=0, ay=-34):
        return dict(x=x, y=y, text=text, showarrow=True, arrowcolor=colour, arrowhead=0, ax=ax, ay=ay,
                    font=dict(color=colour, size=13))

    # the source sits a fixed number of pixels under the plot, in short lines so it fits on phones
    source = dict(xref="paper", yref="paper", x=0, y=0, xanchor="left", yanchor="top", yshift=-52,
                  align="left", showarrow=False, font=dict(color=DIM, size=11),
                  text="Data: NSIDC Sea Ice Index G02135 v4,<br>September mean extent, 1979–2025.<br>"
                       "Figure: team make-no-mistake.")
    start_notes = [label(1999, v1999, f"1999: {v1999:.1f}", ICE, ay=36),
                   dict(x=2025.4, y=7.4, xanchor="right", align="right", text="✎ Drag here to<br>draw your guess<br>for 2000–2025",
                        showarrow=False, font=dict(color=TEXT, size=14)),
                   source]
    reveal_notes = [label(1999, v1999, f"1999: {v1999:.1f}", ICE, ay=36),
                    label(low_year, v_low, f"{low_year}: {v_low:.1f}<br>record low", EMBER, ay=30),
                    label(2025, v2025, f"2025: {v2025:.1f}", EMBER, ax=-10, ay=-40),
                    dict(x=2025.4, y=7.4, xanchor="right", align="right", showarrow=False, font=dict(color=TEXT, size=14),
                         text=f"{v1999 - v2025:.1f} million km²<br>less ice<br>than in 1999"),
                    source,
                    # the reader's score: filled in by the script below; the corner under the
                    # 1979-1999 line is always empty, so the text never covers data
                    dict(x=1979.2, y=0.25, xanchor="left", yanchor="bottom", align="left", showarrow=False,
                         font=dict(color=TEXT, size=14), text=" ")]

    button_style = dict(type="buttons", direction="right", showactive=False, x=0, xanchor="left",
                        y=1.06, yanchor="bottom", pad=dict(r=8), bgcolor="#12263d", bordercolor=DIM,
                        font=dict(color=TEXT, size=14))
    fig.update_layout(
        title=dict(text="September ice kept falling after 1999.<br>Draw how far, then check", x=0.02,
                   y=0.97, font=dict(size=19, color=TEXT)),
        height=540, autosize=True, margin=dict(l=62, r=24, t=130, b=120),
        paper_bgcolor=NIGHT, plot_bgcolor=NIGHT, font=dict(family="Georgia, 'Times New Roman', serif", color=TEXT),
        showlegend=False, hovermode="closest", dragmode="drawopenpath",
        newshape=dict(line=dict(color=TEXT, width=3, dash="dot")),
        shapes=[zone], annotations=start_notes,
        xaxis=dict(range=[1978.5, 2025.8], fixedrange=True, gridcolor=GRID, tickcolor=DIM, color=DIM,
                   dtick=10, tickangle=0, title="Year"),
        yaxis=dict(range=[0, 8.3], fixedrange=True, gridcolor=GRID, color=DIM, zeroline=False,
                   title="September sea-ice extent (million km²)"),
        updatemenus=[dict(button_style, buttons=[
            dict(label="Show what happened", method="update",
                 args=[{"visible": [True, True]}, {"annotations": reveal_notes}]),
            dict(label="Draw again", method="update",
                 args=[{"visible": [True, False]}, {"annotations": start_notes, "shapes": [zone]}]),
        ])],
    )
    # Two small scripts run on the chart (plotly.js events):
    # 1. One guess at a time: when a new line is drawn, the earlier one is removed. The kept line is
    #    locked, so pressing on it starts a new drawing instead of moving it.
    # 2. Score, shown after "Show what happened": for every year the drawn line covers, how far it
    #    is from the real value. 0% = no better than a flat line from 1999 (nothing changed),
    #    100% = exactly the real line: score = 100 * (1 - error of the line / error of the flat line).
    truth_json = json.dumps([[int(y), round(float(v), 3)] for y, v in zip(years, ice) if y >= 2000])
    scripts = """
    var gd = document.getElementById('you-draw-it-chart');
    var TRUTH = __TRUTH__, START = __START__, SCORE_NOTE = 5;

    function drawnPoints() {
      var drawn = (gd.layout.shapes || []).filter(function (s) { return s.type === 'path'; });
      if (!drawn.length) return null;
      var nums = drawn[drawn.length - 1].path.match(/-?[0-9.]+(e-?[0-9]+)?/g).map(Number), pts = [];
      for (var i = 0; i + 1 < nums.length; i += 2) pts.push([nums[i], nums[i + 1]]);
      return pts.sort(function (a, b) { return a[0] - b[0]; });
    }
    function guessAt(pts, x) {
      for (var i = 0; i + 1 < pts.length; i++) {
        var a = pts[i], b = pts[i + 1];
        if (a[0] <= x && x <= b[0]) return b[0] === a[0] ? (a[1] + b[1]) / 2 : a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]);
      }
      return null;
    }
    function scoreText() {
      // phones: short lines in a smaller font, so the text stays in the empty corner
      var narrow = gd.offsetWidth < 520;
      var span = function (size, colour, t) { return "<span style='font-size:" + size + "px;color:" + colour + "'>" + t + "</span>"; };
      var plain = function (t) { return narrow ? span(12, '#e9f2f8', t) : t; };
      var pts = drawnPoints();
      if (!pts) return plain(narrow ? 'Draw a line in the<br>shaded area<br>to get a score' : 'Draw a line in the shaded area to get a score');
      var err = 0, base = 0, n = 0;
      TRUTH.forEach(function (t) {
        var g = guessAt(pts, t[0]);
        if (g === null) return;
        err += Math.abs(g - t[1]); base += Math.abs(START - t[1]); n++;
      });
      if (n < 13) return plain(narrow ? 'Draw across the<br>whole shaded area<br>to get a score' : 'Draw across the whole shaded area to get a score');
      var score = Math.max(0, Math.min(100, Math.round(100 * (1 - err / base))));
      var gap = (err / n).toFixed(1) + ' million km²';
      if (narrow) {
        return span(16, '#f4a259', '<b>You got ' + score + '%</b>') + '<br>' +
               span(12, '#e9f2f8', 'Average gap:<br>' + gap) + '<br>' +
               span(10, '#9fb4c6', '0% = flat line from 1999<br>100% = the real line');
      }
      return span(18, '#f4a259', '<b>You got ' + score + '% of the way there</b>') + '<br>' +
             'On average your line was ' + gap + ' away<br>' +
             span(11, '#9fb4c6', '0% = a flat line from 1999 · 100% = the real line');
    }
    function updateScore() {
      var notes = gd.layout.annotations || [];
      if (!gd.data[1].visible || notes.length <= SCORE_NOTE) return;
      var text = scoreText();
      if (notes[SCORE_NOTE].text !== text) {
        var change = {}; change['annotations[' + SCORE_NOTE + '].text'] = text;
        Plotly.relayout(gd, change);
      }
    }
    gd.on('plotly_update', updateScore);
    gd.on('plotly_relayout', function () {
      var shapes = gd.layout.shapes || [];
      var drawn = shapes.filter(function (s) { return s.type === 'path'; });
      var last = drawn[drawn.length - 1];
      if (drawn.length > 1 || (last && last.editable !== false)) {
        var keep = shapes.filter(function (s) { return s.type !== 'path'; });
        keep.push(Object.assign({}, last, {editable: false}));
        Plotly.relayout(gd, {shapes: keep});
      } else {
        updateScore();
      }
    });
    """.replace("__TRUTH__", truth_json).replace("__START__", f"{v1999:.3f}")
    chart = fig.to_html(full_html=False, include_plotlyjs="cdn", div_id="you-draw-it-chart",
                        post_script=scripts,
                        config=dict(responsive=True, displaylogo=False, scrollZoom=False,
                                    displayModeBar=False))
    page = (
        "<!DOCTYPE html>\n<html lang='en'>\n<head>\n<meta charset='utf-8'>\n"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>\n"
        "<title>Draw the ice</title>\n"
        f"<style>html, body {{ margin: 0; background: {NIGHT}; }} #you-draw-it-chart {{ touch-action: none; }}</style>\n"
        "</head>\n<body>\n" + chart + "\n</body>\n</html>\n"
    )
    (VISUALS / "fig_you_draw_it.html").write_text(page, encoding="utf-8")


# ---------------------------------------------------------------- advanced: animation
def figure_cycle_animation():
    threshold = september_1980s_average()
    daily = pd.read_csv(PROCESSED / "ice_daily.csv", parse_dates=["date"])
    daily = daily[daily["year"].between(1979, 2025)].copy()
    daily["day_of_year"] = daily["date"].dt.day_of_year
    curves = {year: part for year, part in daily.groupby("year")}
    years = sorted(curves)
    days_below = pd.read_csv(PROCESSED / "q1_days_below.csv").set_index("year")["days_below"]
    colours = LinearSegmentedColormap.from_list("night", ["#3a6ea5", ICE, EMBER])

    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.set_xticks(MONTH_STARTS, MONTHS)
    ax.set_xlim(1, 366)
    ax.set_ylim(0, 17.5)
    ax.set_xlabel("Month")
    ax.set_ylabel("Daily sea-ice extent (million km²)")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.axhline(threshold, color=TEXT, ls=(0, (4, 4)), lw=1.3)
    ax.text(5, threshold - 0.75, f"1980s September average ({threshold:.2f} million km²)", color=TEXT, fontsize=9)
    year_text = ax.text(0.5, 0.12, "", transform=ax.transAxes, ha="center", fontsize=26, fontweight="bold",
                        color=TEXT)
    days_text = ax.text(0.5, 0.04, "", transform=ax.transAxes, ha="center", fontsize=11.5, color=EMBER)
    fig.suptitle("Each new year dips lower and stays under the 1980s summer level longer", x=0.01, ha="left",
                 fontsize=12, fontweight="bold")
    fig.text(0.01, 0.012, SOURCE_ICE, fontsize=7, color=DIM)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    lines = []

    def draw(frame):
        if frame < len(years) and len(lines) == frame:
            year = years[frame]
            for old in lines:
                old.set_alpha(0.3)
                old.set_linewidth(0.8)
            part = curves[year]
            new, = ax.plot(part["day_of_year"], part["extent"], lw=2.4,
                           color=colours((year - years[0]) / (years[-1] - years[0])))
            lines.append(new)
            year_text.set_text(str(year))
            days_text.set_text(f"{days_below.get(year, 0)} days below the line")
        return lines

    frames = list(range(len(years))) + [len(years)] * 8  # hold the last year for two seconds
    FuncAnimation(fig, draw, frames=frames).save(VISUALS / "fig_cycle_animation.gif", writer=PillowWriter(fps=4),
                                                 dpi=90)
    plt.close(fig)


def main():
    VISUALS.mkdir(exist_ok=True)
    print("why 1979: %.2f vs %.2f C per decade, %.0f%% of CO2 rise after 1979" % figure_why_1979())
    print("days a year below 6 / above 15 million km2:", {k: tuple(round(float(v), 1) for v in c)
                                                        for k, c in figure_daily_distribution().items()})
    print("monthly change, % (Jan-Dec):", np.round(figure_monthly_loss(), 1).tolist())
    figure_relationships()
    figure_you_draw_it()
    figure_cycle_animation()
    print("Saved the six website figures to visuals/")


if __name__ == "__main__":
    main()
