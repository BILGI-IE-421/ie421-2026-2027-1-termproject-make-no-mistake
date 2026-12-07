"""Story icons -> draft/img/*.svg and draft/img/numbers.json.

Run:  python scripts/story_visuals.py
Reads only committed CSVs in data/processed. No network. Transparent background.
Icon size is fixed; only the count (or, for the circles, the area) changes.
Every number the page quotes is computed here and written to numbers.json.
"""
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle, Rectangle, Wedge

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data" / "processed"
FONTS = ROOT / "draft" / "fonts"
OUT = ROOT / "draft" / "img"
OUT.mkdir(parents=True, exist_ok=True)

# story palette (CARD = the white figure card of the page, the same in every page theme)
CARD, INK, INK_SOFT, GRID = "#FFFFFF", "#22313F", "#5A6772", "#E3E6E8"
EARLY, RECENT, RECENT_INK = "#0072B2", "#E69F00", "#A85C00"
# Contrast (WCAG, graphics need 3:1 against what is next to them). The Okabe-Ito orange #E69F00 is only
# 2.3:1 on white and 1.8:1 next to a light grey square, so orange shapes get a dark-orange edge
# (RECENT_INK, 5.0:1 on white). Empty squares are white with a grey edge (EMPTY_EDGE, 3.6:1 on white).
EMPTY_EDGE = "#7D8891"
EDGE_LW = 1.0  # points


def contrast(a, b):
    """WCAG contrast ratio of two colours (1 to 21)."""
    def lum(c):
        lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in to_rgb(c)]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def edge_of(fill):
    """Edge colour for a filled shape: dark orange around orange; the fill itself otherwise."""
    return RECENT_INK if fill == RECENT else fill

for ttf in ("LibreFranklin-Regular.ttf", "LibreFranklin-Bold.ttf"):
    font_manager.fontManager.addfont(str(FONTS / ttf))
plt.rcParams.update({"font.family": ["Libre Franklin", "DejaVu Sans"], "svg.fonttype": "path"})

for name in ("q1_summary", "q2_spring_link", "q3_co2_rate", "yearly", "monthly_joined"):
    if not (PROC / f"{name}.csv").exists():
        raise SystemExit(f"missing data/processed/{name}.csv")

q1 = pd.read_csv(PROC / "q1_summary.csv").set_index("item")
q2 = pd.read_csv(PROC / "q2_spring_link.csv").set_index("step")
q3 = pd.read_csv(PROC / "q3_co2_rate.csv").set_index("break_year")
yearly = pd.read_csv(PROC / "yearly.csv").set_index("year")
monthly = pd.read_csv(PROC / "monthly_joined.csv")
numbers = {}


def save(fig, name):
    fig.savefig(OUT / name, format="svg", bbox_inches="tight", transparent=True)
    plt.close(fig)


def square(ax, x, y, w, h, fill=None):
    """One square: filled (with its edge, see edge_of) or, when fill is None, empty (white, grey edge)."""
    if fill is None:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=CARD, edgecolor=EMPTY_EDGE, lw=EDGE_LW))
    else:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge_of(fill), lw=EDGE_LW))


def squares(ax, n_total, n_fill, cols, fill, size=1.0, gap=0.25):
    """n_total equal squares, row by row from top-left; the first n_fill are coloured, the rest empty."""
    for i in range(n_total):
        r, c = divmod(i, cols)
        square(ax, c * (size + gap), -(r + 1) * (size + gap) + gap, size, size, fill if i < n_fill else None)
    rows = math.ceil(n_total / cols)
    return cols * (size + gap) - gap, rows * (size + gap) - gap


def frame(ax, w, top, bottom):
    ax.set_xlim(0, w)
    ax.set_ylim(-bottom, top)
    ax.set_aspect("equal")
    ax.axis("off")


# 1) two circles, area proportional to September ice extent (radius = k * sqrt(area))
thr = round(yearly.loc[1980:1989, "september_ice_extent"].mean(), 3)
recent = round(yearly.loc[2016:2025, "september_ice_extent"].mean(), 3)
numbers["threshold_1980s_september_mkm2"] = thr
numbers["september_2016_2025_mean_mkm2"] = recent
numbers["september_area_ratio"] = round(recent / thr, 4)
fig, ax = plt.subplots(figsize=(6, 3.6))
k = 0.55
r1, r2 = k * math.sqrt(thr), k * math.sqrt(recent)
x2 = 2 * r1 + 0.6 + r2
ax.add_patch(Circle((r1, r1), r1, facecolor=EARLY, edgecolor=edge_of(EARLY), lw=2.5))
ax.add_patch(Circle((x2, r1), r2, facecolor=RECENT, edgecolor=edge_of(RECENT), lw=2.5))
ax.text(r1, r1, f"{thr:.2f}", ha="center", va="center", color=CARD, fontsize=24, weight="bold")
ax.text(x2, r1, f"{recent:.2f}", ha="center", va="center", color=INK, fontsize=24, weight="bold")
ax.text(r1, -0.25, "1980s September average\n(million km²)", ha="center", va="top", color=INK, fontsize=11)
ax.text(x2, -0.25, "2016–2025 September average\n(million km²)", ha="center", va="top", color=INK, fontsize=11)
ax.set_xlim(-0.1, x2 + r2 + 0.1)
ax.set_ylim(-1.1, 2 * r1 + 0.1)
ax.set_aspect("equal")
ax.axis("off")
save(fig, "ice_circles.svg")

# 2) calendar: 365 squares per period, the period's average days below the 1980s September level filled
d80 = round(q1.loc["decade 1980-1989", "days_below"])
d20 = round(q1.loc["decade 2020-2025", "days_below"])
numbers["days_below_1980_1989_mean"] = d80
numbers["days_below_2020_2025_mean"] = d20
fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
for ax, n, lab, col in ((axes[0], d80, "1980–1989 average", EARLY), (axes[1], d20, "2020–2025 average", RECENT)):
    w, h = squares(ax, 365, n, cols=19, fill=col)
    frame(ax, w, 3.2, h)
    ax.text(0, 0.8, f"{n} days", fontsize=22, weight="bold", color=INK, va="bottom")
    ax.text(w, 0.8, lab, fontsize=11, color=INK_SOFT, va="bottom", ha="right")
save(fig, "calendar_days.svg")

# 3) decades: every square = 5 days, integer label (the last square is filled in part)
decades = [("1980s", "decade 1980-1989"), ("1990s", "decade 1990-1999"), ("2000s", "decade 2000-2009"),
           ("2010s", "decade 2010-2019"), ("2020–25", "decade 2020-2025")]
numbers["days_below_by_decade"] = {lab: round(q1.loc[item, "days_below"]) for lab, item in decades}
fig, ax = plt.subplots(figsize=(8, 3.8))
top_n = math.ceil(max(numbers["days_below_by_decade"].values()) / 5)  # squares in the longest row
step = 1.25
x0 = 4.0  # room for the decade label on the left
for i, (lab, _) in enumerate(decades):
    days = numbers["days_below_by_decade"][lab]
    col = EARLY if i == 0 else RECENT
    y = -i * 1.7
    for j in range(top_n):
        part = min(max(days / 5 - j, 0), 1)
        square(ax, x0 + j * step, y, 1, 1)                       # empty square
        if part > 0:
            square(ax, x0 + j * step, y, part, 1, col)          # filled (the last one only in part)
    ax.text(x0 - 0.5, y + 0.5, lab, ha="right", va="center", fontsize=13, color=INK_SOFT)
    ax.text(x0 + top_n * step + 0.3, y + 0.5, f"{days}", ha="left", va="center", fontsize=20, weight="bold",
            color=INK)
ax.text(x0, 1.9, "Days a year below the 1980s September level (each square = 5 days)", fontsize=10.5,
        color=INK_SOFT, va="bottom")
ax.set_xlim(0, x0 + top_n * step + 2.5)
ax.set_ylim(-5 * 1.7 + 0.4, 2.7)
ax.set_aspect("equal")
ax.axis("off")
save(fig, "decades_steps.svg")

# 4) month wheel: colour depth = % change of the monthly mean, 1980-1989 -> 2016-2025 (same as figure_monthly_loss)
monthly = monthly[monthly["n_days"] >= 10]  # Dec 1987 / Jan 1988 rest on a few days only
mean80 = monthly[monthly["year"].between(1980, 1989)].groupby("month")["ice_extent"].mean()
mean20 = monthly[monthly["year"].between(2016, 2025)].groupby("month")["ice_extent"].mean()
change = (mean20 / mean80 - 1) * 100
names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
numbers["month_change_percent"] = {n: round(float(change[i + 1]), 1) for i, n in enumerate(names)}
lo, hi = to_rgb(CARD), to_rgb(RECENT_INK)
worst = float(change.min())


def shade_of(t):
    """Colour depth for t = loss / largest loss (0 to 1): from pale to dark orange."""
    return tuple(lo[c] + (hi[c] - lo[c]) * (0.12 + 0.88 * t) for c in range(3))


fig, ax = plt.subplots(figsize=(5.2, 5.9))
for i, name in enumerate(names):
    a0 = 90 - i * 30          # January starts at 12 o'clock, months run clockwise
    t = min(float(change[i + 1]) / worst, 1.0)
    shade = shade_of(t)
    # every slice has a dark-orange edge, so even the palest one stands out from the white card
    ax.add_patch(Wedge((0, 0), 1.0, a0 - 30, a0, width=0.62, facecolor=shade, edgecolor=RECENT_INK, lw=1.2))
    mid = math.radians(a0 - 15)
    label = INK if contrast(INK, shade) >= contrast(CARD, shade) else CARD   # the label colour that reads best
    ax.text(0.69 * math.cos(mid), 0.69 * math.sin(mid), f"{round(float(change[i + 1])):d}%".replace("-", "−"),
            ha="center", va="center", fontsize=11, weight="bold", color=label)
    ax.text(1.12 * math.cos(mid), 1.12 * math.sin(mid), name, ha="center", va="center", fontsize=11, color=INK)
# the centre stays empty (the title is on the page card). Legend for the colour depth, under the wheel:
# five sample shades from a small to the largest loss, labelled at both ends
for k, t in enumerate((0.2, 0.4, 0.6, 0.8, 1.0)):
    ax.add_patch(Rectangle((-0.4 + k * 0.16, -1.5), 0.16, 0.1, facecolor=shade_of(t), edgecolor=RECENT_INK, lw=1))
ax.text(-0.46, -1.45, "smaller loss", ha="right", va="center", fontsize=10, color=INK_SOFT)
ax.text(0.46, -1.45, "larger loss", ha="left", va="center", fontsize=10, color=INK_SOFT)
ax.set_xlim(-1.3, 1.3)
ax.set_ylim(-1.62, 1.3)
ax.set_aspect("equal")
ax.axis("off")
save(fig, "month_wheel.svg")

# 5) waffle: r_squared of the year-to-year change, as a share of 100
r2_val = float(q2.loc["year_to_year_change", "r_squared"])
pct = round(r2_val * 100)
numbers["spring_vs_september_r_squared"] = round(r2_val, 4)
numbers["spring_vs_september_waffle_filled"] = pct
fig, ax = plt.subplots(figsize=(3.6, 4.0))
w, h = squares(ax, 100, pct, cols=10, fill=RECENT)
frame(ax, w, 0, h + 1.4)
ax.text(w / 2, -h - 0.5, f"{pct} of 100 squares", ha="center", va="top", fontsize=11, color=INK)
save(fig, "waffle_17.svg")

# numbers only (no picture): CO2 rise and the Q3 slopes
y0, y1 = int(yearly.index.min()), int(yearly.index.max())
dco2 = float(yearly.loc[y1, "co2_annual_mean"] - yearly.loc[y0, "co2_annual_mean"])
numbers["co2_first_year"], numbers["co2_last_year"] = y0, y1
numbers["co2_rise_ppm"] = round(dco2, 3)
numbers["co2_steps_of_10_ppm"] = int(dco2 // 10)
numbers["q3_2000_slope_before_per10ppm_mkm2"] = round(float(q3.loc[2000, "slope_before_per10"]), 4)
numbers["q3_2000_slope_after_per10ppm_mkm2"] = round(float(q3.loc[2000, "slope_after_per10"]), 4)

(OUT / "numbers.json").write_text(json.dumps(numbers, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(numbers, indent=2, ensure_ascii=False))
