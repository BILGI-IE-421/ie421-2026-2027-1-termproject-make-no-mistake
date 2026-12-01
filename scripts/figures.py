"""Make the figures shown on the website (index.html).

Run from the repository root, after preprocess.py, q1_days_below.py, q2_spring_link.py
and q3_co2_rate.py:
    python scripts/figures.py

Writes to visuals/:
    fig0_hook_floes.png        opening picture: September ice per decade as shrinking floes
    fig1_days_below.png        trend over time: days per year below the 1980s September average
    fig2_monthly_loss.png      comparison across categories: each month, 1980s vs 2010s, with spread
    fig3_daily_distribution.png distribution: daily extent in 1980-1989 vs 2016-2025
    fig4_spring_link.png       relationship (question 2): spring temperature vs September ice
    fig5_co2_rate.png          relationship (question 3): September ice per 10 ppm CO2, before/after 2000
    fig6_daily_cycles.html     interactive (plotly): every year's daily curve, pick a year
    fig7_cycle_animation.gif   advanced (animation): the yearly cycle drawn year by year
    fig8_why_1979.png          context: temperature since 1880 and CO2 since 1959, our 1979-2025 window marked

Rules we follow for every static figure: a title that states the finding, labels with
units, bars and areas that start at zero, a colour-blind-safe palette and a source caption.
In the opening picture every floe's AREA is proportional to the value it shows.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon
from scipy import stats

from q1_days_below import load_filled_daily, september_1980s_average

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
VISUALS = ROOT / "visuals"

# Colour-blind-safe colours (seaborn "colorblind" palette)
BLUE = "#0173b2"
ORANGE = "#de8f05"
GREY = "#c8c8c8"
SOURCE_ICE = "Source: NSIDC Sea Ice Index G02135 v4 (daily Arctic sea-ice extent). Figure: team make-no-mistake."
SOURCE_TEMP = "Sources: NSIDC Sea Ice Index G02135 v4; NASA GISTEMP v4. Figure: team make-no-mistake."
SOURCE_CO2 = "Sources: NSIDC Sea Ice Index G02135 v4; NOAA Mauna Loa CO2. Figure: team make-no-mistake."
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH_STARTS = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]  # day of year


def add_source(fig, text):
    fig.text(0.01, 0.01, text, fontsize=8, color="gray")


# ---------------------------------------------------------------- 0. opening picture
def polar_bear(ax, x, y, s, z=10):
    """A simple polar bear standing with its feet at (x, y); s = scale."""
    kw = dict(fc="white", ec="#1b1b1b", lw=1.6, zorder=z)
    for dx in (-0.62, -0.32, 0.22, 0.5):  # legs
        ax.add_patch(FancyBboxPatch((x + dx * s - 0.11 * s, y), 0.22 * s, 0.45 * s,
                                    boxstyle=f"round,pad=0,rounding_size={0.08 * s}", **kw))
    ax.add_patch(Ellipse((x, y + 0.6 * s), 1.7 * s, 0.85 * s, **kw))                 # body
    ax.add_patch(Circle((x + 0.62 * s, y + 1.25 * s), 0.11 * s, **kw))              # ears
    ax.add_patch(Circle((x + 0.9 * s, y + 1.27 * s), 0.11 * s, **kw))
    ax.add_patch(Circle((x + 0.82 * s, y + 0.98 * s), 0.34 * s, **kw))             # head
    ax.add_patch(Ellipse((x + 1.12 * s, y + 0.9 * s), 0.38 * s, 0.24 * s, **kw))    # snout
    ax.add_patch(Circle((x + 1.3 * s, y + 0.93 * s), 0.055 * s, fc="#1b1b1b", zorder=z + 1))
    ax.add_patch(Circle((x + 0.9 * s, y + 1.07 * s), 0.04 * s, fc="#1b1b1b", zorder=z + 1))


def floe_outline(cx, cy, area, seed, squash=0.38):
    """Irregular floe outline whose (unsquashed) area equals `area` exactly."""
    rng = np.random.default_rng(seed)
    theta = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    r = (1 + 0.10 * np.sin(3 * theta + rng.uniform(0, 6)) + 0.07 * np.cos(5 * theta + rng.uniform(0, 6))
         + 0.03 * np.sin(11 * theta + rng.uniform(0, 6)))
    x, y = r * np.cos(theta), r * np.sin(theta)
    area_now = 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
    k = np.sqrt(area / area_now)
    return np.column_stack([cx + k * x, cy + k * y * squash])


def figure_0_hook():
    yearly = pd.read_csv(PROCESSED / "yearly.csv")
    decades = [(1980, 1989, "1980s"), (1990, 1999, "1990s"), (2000, 2009, "2000s"),
               (2010, 2019, "2010s"), (2020, 2025, "2020–25")]
    september = [yearly.loc[yearly["year"].between(a, b), "september_ice_extent"].mean() for a, b, _ in decades]

    cream, ocean = "#f4ecd8", "#1d4e89"
    fig = plt.figure(figsize=(16, 8.2), facecolor=cream)
    fig.text(0.03, 0.95, "THE BEAR'S SUMMER FLOOR IS SHRINKING", fontsize=26, color="#1b1b1b", va="top",
             fontweight="bold")
    fig.text(0.03, 0.875, "Average September sea-ice extent per decade. Each floe's area is drawn in proportion "
             "to it; the bear stays the same size.", fontsize=13, color="#444444", va="top")
    ax = fig.add_axes((0.02, 0.08, 0.96, 0.72))
    ax.set_facecolor(ocean)
    ax.set_xlim(0, 25)
    ax.set_ylim(-4.2, 4.2)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    waves = np.random.default_rng(3)
    for _ in range(70):
        wx, wy = waves.uniform(0, 25), waves.uniform(-4, 4)
        t = np.linspace(0, np.pi, 12)
        ax.plot(wx + 0.25 * t, wy + 0.06 * np.sin(2 * t), color="#3d6fa8", lw=1.2, zorder=1)

    unit = 3.4 / september[0]  # floe area per million km2
    for i, (value, (_, _, name)) in enumerate(zip(september, decades)):
        cx, cy = 2.6 + i * 4.95, -0.4
        top = floe_outline(cx, cy, unit * value * np.pi, seed=i + 7)
        side = top.copy()
        side[:, 1] -= 0.28
        ax.add_patch(Polygon(side, closed=True, fc="#9cc9e8", ec="#1b1b1b", lw=1.8, zorder=3))
        ax.add_patch(Polygon(top, closed=True, fc="#eaf6ff", ec="#1b1b1b", lw=1.8, zorder=4))
        polar_bear(ax, cx - 0.2, cy - 0.15, 0.85, z=6)
        ax.text(cx, -2.55, name, ha="center", fontsize=17, color="white", fontweight="bold")
        ax.text(cx, -3.25, f"{value:.2f} million km²", ha="center", fontsize=12, color="white")
        label = "baseline" if i == 0 else f"{(value / september[0] - 1) * 100:.0f}%"
        ax.text(cx, 2.15, label, ha="center", va="center", fontsize=13 if i == 0 else 20,
                color="#1b1b1b" if i == 0 else "#d62828", fontweight="normal" if i == 0 else "bold",
                bbox=dict(boxstyle="round,pad=0.3", fc=cream, ec="#1b1b1b" if i == 0 else "#d62828", lw=1.8))
    add_source(fig, SOURCE_ICE + " 2020–25 = six years only.")
    fig.savefig(VISUALS / "fig0_hook_floes.png", dpi=150, facecolor=cream)
    plt.close(fig)


# ---------------------------------------------------------------- 1. trend over time
def figure_1_days_below():
    table = pd.read_csv(PROCESSED / "q1_days_below.csv")
    years = table["year"]
    days = table["days_below"]

    # Straight-line trend (q1_onset.py shows a straight line fits better than a late start)
    slope, intercept = np.polyfit(years, days, 1)
    early = days[years <= 1988].mean()
    recent = days[years >= 2016].mean()

    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.bar(years, days, color=BLUE, label="Days below the threshold")
    ax.plot(years, intercept + slope * years, color=ORANGE, linewidth=2.5,
            label=f"Straight-line trend: +{10 * slope:.0f} days per decade")
    ax.set_xlabel("Year")
    ax.set_ylabel("Days per year")
    ax.set_title("Arctic sea ice now spends about three months a year below its 1980s September level",
                 fontsize=12, loc="left")
    ax.text(1979, 112, f"1979-1988 average: {early:.0f} days     2016-2025 average: {recent:.0f} days",
            fontsize=10)
    ax.set_ylim(0, 120)
    ax.legend(loc="upper left", bbox_to_anchor=(0, 0.93))
    fig.subplots_adjust(bottom=0.15)
    add_source(fig, SOURCE_ICE + " Threshold: mean September extent 1980-1989 = 7.21 million km².")
    fig.savefig(VISUALS / "fig1_days_below.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- 2. comparison across categories
def figure_2_monthly_loss():
    monthly = pd.read_csv(PROCESSED / "monthly_joined.csv")
    monthly = monthly[monthly["n_days"] >= 10]  # Dec 1987 / Jan 1988 rest on a few days only
    groups = [((1980, 1989), "1980s", BLUE), ((2010, 2019), "2010s", ORANGE)]
    width = 0.36
    fig, ax = plt.subplots(figsize=(11, 5.8))
    means = {}
    for k, ((a, b), name, colour) in enumerate(groups):
        part = monthly[monthly["year"].between(a, b)]
        data = [part.loc[part["month"] == m, "ice_extent"].to_numpy() for m in range(1, 13)]
        means[name] = np.array([d.mean() for d in data])
        positions = np.arange(1, 13) + (k - 0.5) * width
        boxes = ax.boxplot(data, positions=positions, widths=width * 0.9, patch_artist=True,
                           medianprops=dict(color="black"), flierprops=dict(marker="o", markersize=3))
        for patch in boxes["boxes"]:
            patch.set_facecolor(colour)
            patch.set_alpha(0.8)
        ax.plot([], [], color=colour, lw=8, alpha=0.8, label=f"{name} (one value per year)")
    loss = (means["2010s"] / means["1980s"] - 1) * 100
    for m in range(12):
        ax.text(m + 1, means["1980s"][m] + 1.0, f"{loss[m]:.0f}%", ha="center", fontsize=9,
                color="#b03a1a" if loss[m] <= -20 else "black", fontweight="bold" if loss[m] <= -20 else "normal")
    ax.set_xticks(range(1, 13), MONTHS)
    ax.set_ylim(0, 18)
    ax.set_xlabel("Month")
    ax.set_ylabel("Monthly mean sea-ice extent (million km²)")
    ax.set_title("Every month lost ice, but late summer lost the most: September −35%, March −7%",
                 fontsize=12, loc="left")
    ax.legend(loc="lower left", frameon=False)
    fig.subplots_adjust(bottom=0.15)
    add_source(fig, SOURCE_ICE + " Boxes: middle 50% of the 10 years, line = median. Percent = change of the mean.")
    fig.savefig(VISUALS / "fig2_monthly_loss.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- 3. distribution
def figure_3_distribution():
    threshold = september_1980s_average()
    filled = load_filled_daily()
    periods = [((1980, 1989), "1980–1989", BLUE), ((2016, 2025), "2016–2025", ORANGE)]
    bins = np.arange(3.0, 17.0 + 0.25, 0.25)
    fig, ax = plt.subplots(figsize=(11, 5.6))
    for (a, b), name, colour in periods:
        values = filled[(filled.index.year >= a) & (filled.index.year <= b)].dropna()
        n_years = b - a + 1
        below = (values < threshold).sum() / n_years
        counts, edges = np.histogram(values, bins=bins)
        ax.stairs(counts / n_years, edges, color=colour, lw=2, fill=True, alpha=0.35,
                  label=f"{name}: {below:.0f} days a year below the line")
        ax.stairs(counts / n_years, edges, color=colour, lw=2)
    ax.axvline(threshold, color="black", ls="--", lw=1.5)
    ax.text(threshold - 0.1, ax.get_ylim()[1] * 0.92, "1980s September average\n(7.21 million km²)",
            ha="right", va="top", fontsize=9)
    ax.set_xlim(bins[0], bins[-1])
    ax.set_ylim(bottom=0)
    ax.set_xlabel("Daily sea-ice extent (million km²)")
    ax.set_ylabel("Days per year in each 0.25 million km² bin")
    ax.set_title("The whole year shifted toward less ice; the low-ice tail left of the line grew most",
                 fontsize=12, loc="left")
    ax.legend(loc="upper right")
    fig.subplots_adjust(bottom=0.15)
    add_source(fig, SOURCE_ICE + " Single missing days before Aug 1987 filled as in q1_days_below.py.")
    fig.savefig(VISUALS / "fig3_daily_distribution.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- 4. relationship, question 2
def scatter_with_band(ax, x, y, colour):
    n = len(x)
    slope, intercept = np.polyfit(x, y, 1)
    resid = y - (slope * x + intercept)
    s = np.sqrt((resid ** 2).sum() / (n - 2))
    grid = np.linspace(x.min(), x.max(), 100)
    half = stats.t.ppf(0.975, n - 2) * s * np.sqrt(1 / n + (grid - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
    line = slope * grid + intercept
    ax.fill_between(grid, line - half, line + half, color=colour, alpha=0.18, label="95% confidence band")
    ax.plot(grid, line, color=colour, lw=2, label="Straight-line fit")
    ax.scatter(x, y, s=26, color=colour, edgecolor="white", linewidth=0.5, zorder=3)
    ax.axhline(0, color="gray", lw=0.8, ls=":")
    ax.axvline(0, color="gray", lw=0.8, ls=":")


def figure_4_spring_link():
    yearly = pd.read_csv(PROCESSED / "yearly.csv")
    results = pd.read_csv(PROCESSED / "q2_spring_link.csv").set_index("method")
    years = yearly["year"].to_numpy(float)
    spring = yearly["nh_spring_anomaly"].to_numpy(float)
    ice = yearly["september_ice_extent"].to_numpy(float)

    def detrend(v):
        b, a = np.polyfit(years, v, 1)
        return v - (b * years + a)

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.4))
    panels = [(axes[0], detrend(spring), detrend(ice), "detrended", "Distance from the long-term trend",
               "Spring temperature above its trend (°C)", "September ice above its trend (million km²)"),
              (axes[1], np.diff(spring), np.diff(ice), "year_to_year_change", "Change from the year before",
               "Change in spring temperature (°C)", "Change in September ice (million km²)")]
    for ax, x, y, key, title, xlabel, ylabel in panels:
        scatter_with_band(ax, x, y, BLUE)
        row = results.loc[key]
        ax.set_title(title, loc="left", fontsize=11)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.text(0.97, 0.95, f"r = {row['r']:.2f}\np = {row['p_permutation']:.3f}", transform=ax.transAxes,
                ha="right", va="top", fontsize=11, bbox=dict(boxstyle="round", fc="white", ec=ORANGE))
        ax.legend(loc="lower left", fontsize=8, frameon=False)
    fig.suptitle("A spring warmer than last year comes with less September ice, but spring explains only "
                 "about a sixth of the swings", x=0.01, ha="left", fontsize=12)
    add_source(fig, SOURCE_TEMP + " NH spring = March–May anomaly. 1979–2025. p: permutation test, 10,000 shuffles.")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(VISUALS / "fig4_spring_link.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- 5. relationship, question 3
def figure_5_co2_rate():
    yearly = pd.read_csv(PROCESSED / "yearly.csv")
    result = pd.read_csv(PROCESSED / "q3_co2_rate.csv").set_index("break_year").loc[2000]
    years = yearly["year"].to_numpy()
    co2 = yearly["co2_annual_mean"].to_numpy(float)
    ice = yearly["september_ice_extent"].to_numpy(float)
    fig, ax = plt.subplots(figsize=(11, 5.8))
    for mask, colour, label, slope, low, high in [
            (years < 2000, BLUE, "1979–1999", result["slope_before_per10"], result["slope_before_ci_low"],
             result["slope_before_ci_high"]),
            (years >= 2000, ORANGE, "2000–2025", result["slope_after_per10"], result["slope_after_ci_low"],
             result["slope_after_ci_high"])]:
        x, y = co2[mask], ice[mask]
        n = len(x)
        fit = stats.linregress(x, y)
        grid = np.linspace(x.min(), x.max(), 100)
        s = np.sqrt(((y - (fit.intercept + fit.slope * x)) ** 2).sum() / (n - 2))
        half = stats.t.ppf(0.975, n - 2) * s * np.sqrt(1 / n + (grid - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
        line = fit.intercept + fit.slope * grid
        ax.fill_between(grid, line - half, line + half, color=colour, alpha=0.2)
        ax.plot(grid, line, color=colour, lw=2.2)
        ax.scatter(x, y, color=colour, s=28, edgecolor="white", linewidth=0.5, zorder=3,
                   label=f"{label}: {slope:+.2f} (95%: {low:+.2f} to {high:+.2f}) million km² per 10 ppm")
    ax.axvline(result["co2_at_break"], color="gray", ls=":", lw=1)
    ax.annotate(f"drop in level at 2000: {result['jump_at_break']:+.2f} million km²",
                xy=(result["co2_at_break"], 6.15), xytext=(result["co2_at_break"] + 5, 6.95), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="gray"))
    for year in (2007, 2012):
        row = yearly[yearly["year"] == year].iloc[0]
        ax.annotate(str(year), (row["co2_annual_mean"], row["september_ice_extent"]), xytext=(6, -10),
                    textcoords="offset points", fontsize=8, color="gray")
    ax.set_xlabel("Annual mean atmospheric CO₂ at Mauna Loa (ppm)")
    ax.set_ylabel("September sea-ice extent (million km²)")
    ax.set_title("Not faster since 2000: about −0.3 million km² per 10 ppm in both periods, after a drop in level",
                 fontsize=12, loc="left")
    ax.legend(loc="upper right", fontsize=8.5, title="Slope", title_fontsize=9)
    fig.subplots_adjust(bottom=0.15)
    add_source(fig, SOURCE_CO2 + " Shaded: 95% confidence band of each line.")
    fig.savefig(VISUALS / "fig5_co2_rate.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- 6. interactive
def daily_curves():
    daily = pd.read_csv(PROCESSED / "ice_daily.csv", parse_dates=["date"])
    daily = daily[daily["year"].between(1979, 2025)].copy()
    daily["day_of_year"] = daily["date"].dt.day_of_year
    return {year: part for year, part in daily.groupby("year")}


def figure_6_interactive():
    threshold = september_1980s_average()
    curves = daily_curves()
    years = sorted(curves)
    start = years.index(2012)  # open on the record low
    fig = go.Figure()
    for k, year in enumerate(years):
        part = curves[year]
        fig.add_trace(go.Scatter(
            x=part["day_of_year"], y=part["extent"], mode="lines", name=str(year),
            line=dict(color=BLUE if k == start else GREY, width=3.5 if k == start else 1),
            customdata=part["date"].dt.strftime("%d %b %Y"),
            hovertemplate="%{customdata}<br>%{y:.2f} million km²<extra></extra>", showlegend=False))
    steps = []
    for k, year in enumerate(years):
        colours = [BLUE if i == k else GREY for i in range(len(years))]
        widths = [3.5 if i == k else 1 for i in range(len(years))]
        steps.append(dict(method="restyle", label=str(year), args=[{"line.color": colours, "line.width": widths}]))
    fig.update_layout(
        title=dict(text="Pick a year: how long did its curve stay under the 1980s September level?"
                        "<br><sup>Move the slider or click any grey line to highlight that year. "
                        f"{SOURCE_ICE}</sup>", x=0.01),
        xaxis=dict(title="Month", tickvals=MONTH_STARTS, ticktext=MONTHS, range=[1, 366]),
        yaxis=dict(title="Daily sea-ice extent (million km²)", range=[0, 17.5]),
        template="simple_white", height=560, margin=dict(l=60, r=30, t=80, b=110), hovermode="closest",
        shapes=[dict(type="line", xref="paper", x0=0, x1=1, yref="y", y0=threshold, y1=threshold,
                     line=dict(color=ORANGE, width=2, dash="dash"), layer="above")],
        annotations=[dict(text=f"1980s September average ({threshold:.2f} million km²)", showarrow=False,
                          xref="paper", yref="y", x=0.01, y=threshold, xanchor="left", yanchor="bottom",
                          font=dict(size=12, color=ORANGE))],
        sliders=[dict(active=start, steps=steps, currentvalue=dict(prefix="Highlighted year: "), pad=dict(t=50))],
    )
    # Clicking a grey line selects that year, exactly like the slider.
    click_js = """
    var gd = document.getElementById('{plot_id}');
    gd.on('plotly_click', function (ev) {
        if (!ev.points || !ev.points.length) return;
        var k = ev.points[0].curveNumber, colours = [], widths = [];
        for (var i = 0; i < gd.data.length; i++) {
            colours.push(i === k ? '%s' : '%s');
            widths.push(i === k ? 3.5 : 1);
        }
        Plotly.restyle(gd, {'line.color': colours, 'line.width': widths});
        Plotly.relayout(gd, {'sliders[0].active': k});
    });
    """ % (BLUE, GREY)
    fig.write_html(VISUALS / "fig6_daily_cycles.html", include_plotlyjs="cdn", full_html=True,
                   config={"displayModeBar": False, "responsive": True}, post_script=click_js)


# ---------------------------------------------------------------- 7. advanced: animation
def figure_7_animation():
    threshold = september_1980s_average()
    curves = daily_curves()
    years = sorted(curves)
    days_below = pd.read_csv(PROCESSED / "q1_days_below.csv").set_index("year")["days_below"]
    cmap = plt.get_cmap("viridis")
    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.set_xticks(MONTH_STARTS, MONTHS)
    ax.set_xlim(1, 366)
    ax.set_ylim(0, 17.5)
    ax.set_xlabel("Month")
    ax.set_ylabel("Daily sea-ice extent (million km²)")
    ax.axhline(threshold, color=ORANGE, ls="--", lw=1.5)
    ax.text(5, threshold - 0.7, "1980s September average", color=ORANGE, fontsize=9)
    ax.set_title("Each new year dips lower and stays under the 1980s summer level longer", loc="left", fontsize=11)
    year_text = ax.text(0.5, 0.11, "", transform=ax.transAxes, ha="center", fontsize=24, fontweight="bold",
                        color="#333333")
    days_text = ax.text(0.5, 0.03, "", transform=ax.transAxes, ha="center", fontsize=11, color=ORANGE)
    add_source(fig, SOURCE_ICE)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lines = []

    def draw(frame):
        if frame < len(years) and len(lines) == frame:
            year = years[frame]
            for old in lines:
                old.set_alpha(0.35)
                old.set_linewidth(0.8)
            part = curves[year]
            new, = ax.plot(part["day_of_year"], part["extent"], lw=2.4,
                           color=cmap((year - years[0]) / (years[-1] - years[0])))
            lines.append(new)
            year_text.set_text(str(year))
            days_text.set_text(f"{days_below.get(year, 0)} days below the line")
        return lines

    frames = list(range(len(years))) + [len(years)] * 8  # hold the last year for two seconds
    FuncAnimation(fig, draw, frames=frames).save(VISUALS / "fig7_cycle_animation.gif", writer=PillowWriter(fps=4),
                                                 dpi=90)
    plt.close(fig)


# ---------------------------------------------------------------- 8. context: why we start in 1979
def figure_8_why_1979():
    """Long records of temperature (from 1880) and CO2 (from 1959) with our 1979-2025 window marked.

    Reads the raw downloads (data/raw/, made by download_data.py) because the processed
    tables start in 1979, the first full year of daily satellite ice data.
    """
    raw = ROOT / "data" / "raw"
    temp = pd.read_csv(raw / "gistemp_nh_monthly.csv", skiprows=1, na_values="***")[["Year", "J-D"]]
    temp = temp.dropna()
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
        ax.axvspan(1979, 2025.5, color=BLUE, alpha=0.08, lw=0)
        ax.axvline(1979, color=BLUE, lw=1.5, ls="--")
    ax1.axhline(0, color="gray", lw=0.8)
    ax1.plot(temp["Year"], temp["J-D"], color="#b03a1a", lw=1.6)
    ax1.set_ylabel("NH temperature anomaly (°C)\nvs 1951–1980")
    ax1.text(1883, 1.45, f"1880–1978: +{before:.2f} °C per decade", fontsize=10)
    ax1.text(1883, 1.2, f"1979–2025: +{after:.2f} °C per decade", fontsize=10, color=BLUE, fontweight="bold")
    ax1.text(1980.5, -0.55, "daily satellite sea-ice\nrecord starts (late 1978)", fontsize=9, color=BLUE)
    ax2.plot(co2.index, co2.values, color="black", lw=1.8)
    ax2.set_ylabel("CO₂ at Mauna Loa (ppm)")
    ax2.set_xlabel("Year")
    ax2.text(1883, co2.max() - 15, f"{co2[1959]:.0f} ppm in 1959 → {co2[1979]:.0f} in 1979 → {co2[2025]:.0f} in 2025:\n"
             f"{share_after:.0f}% of the rise since 1959 came after 1979", fontsize=10)
    ax2.set_xlim(1880, 2026)
    ax1.set_title("We start in 1979 because daily satellite ice data do, and that window holds most of the change",
                  fontsize=12, loc="left")
    fig.subplots_adjust(bottom=0.11, top=0.93, hspace=0.08)
    add_source(fig, "Sources: NASA GISTEMP v4 (Northern Hemisphere, annual mean); NOAA Mauna Loa CO2 (annual mean). "
               "Shaded: the years we analyse. Figure: team make-no-mistake.")
    fig.savefig(VISUALS / "fig8_why_1979.png", dpi=150)
    plt.close(fig)
    return before, after, share_after


def main():
    VISUALS.mkdir(exist_ok=True)
    print("why 1979: %.2f vs %.2f C per decade, %.0f%% of CO2 rise after 1979" % figure_8_why_1979())
    figure_0_hook()
    figure_1_days_below()
    figure_2_monthly_loss()
    figure_3_distribution()
    figure_4_spring_link()
    figure_5_co2_rate()
    figure_6_interactive()
    figure_7_animation()
    print("Saved fig0-fig8 to visuals/")


if __name__ == "__main__":
    main()
