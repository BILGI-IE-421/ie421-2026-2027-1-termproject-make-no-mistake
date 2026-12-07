"""Story-site versions of the six figures -> draft/img/.

Run:  python scripts/story_figures.py
Re-uses scripts/figures.py unchanged: we import it as a module, swap its dark colours for the
light story palette and its fonts for the story fonts, then call its six figure functions.
Needs data/processed (committed) and data/raw (python scripts/download_data.py).
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

import figures  # scripts/figures.py (same folder; unchanged)

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "draft" / "fonts"
OUT = ROOT / "draft" / "img"

# story palette (the figure functions read these module names when they draw)
figures.NIGHT = "#F3EFE6"   # paper (page background)
figures.TEXT = "#14324A"    # ink
figures.DIM = "#4F6578"     # ink-soft
figures.GRID = "#DDD6C8"
figures.ICE = "#0072B2"     # 1980s
figures.EMBER = "#E69F00"   # recent
figures.VISUALS = OUT

# fonts: Atkinson Hyperlegible for all text; DejaVu Sans fills signs it lacks (subscript 2, arrows)
for ttf in ("AtkinsonHyperlegible-Regular.ttf", "AtkinsonHyperlegible-Bold.ttf"):
    font_manager.fontManager.addfont(str(FONTS / ttf))
plt.rcParams.update({
    "figure.facecolor": figures.NIGHT, "axes.facecolor": figures.NIGHT, "savefig.facecolor": figures.NIGHT,
    "text.color": figures.TEXT, "axes.labelcolor": figures.TEXT,
    "xtick.color": figures.DIM, "ytick.color": figures.DIM, "axes.edgecolor": figures.GRID,
    "font.family": ["Atkinson Hyperlegible", "DejaVu Sans"],
})

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    print("why 1979: %.2f vs %.2f C per decade, %.0f%% of CO2 rise after 1979" % figures.figure_why_1979())
    print("days a year below 6 / above 15 million km2:",
          {k: tuple(round(float(v), 1) for v in c) for k, c in figures.figure_daily_distribution().items()})
    print("monthly change, % (Jan-Dec):", [round(float(v), 1) for v in figures.figure_monthly_loss()])
    figures.figure_relationships()
    figures.figure_you_draw_it()
    figures.figure_cycle_animation()
    print("Saved the six story figures to", OUT)
