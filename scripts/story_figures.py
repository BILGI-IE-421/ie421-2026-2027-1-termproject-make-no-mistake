"""Story-site versions of the six figures -> draft/img/.

Run:  python scripts/story_figures.py
Re-uses scripts/figures.py unchanged: we import it as a module, swap its dark colours for the
light story palette and its fonts for the story font, then call its six figure functions.
Needs data/processed (committed) and data/raw (python scripts/download_data.py).
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

import figures  # scripts/figures.py (same folder; unchanged)

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "draft" / "fonts"
OUT = ROOT / "draft" / "img"

# story palette (the figure functions read these module names when they draw).
# CARD is the white figure card of the page; it stays the same in every page theme.
CARD, INK, INK_SOFT, GRID = "#FFFFFF", "#22313F", "#5A6772", "#E3E6E8"
EARLY, RECENT, RECENT_INK = "#0072B2", "#E69F00", "#A85C00"
figures.NIGHT = CARD
figures.TEXT = INK
figures.DIM = INK_SOFT
figures.GRID = GRID
figures.ICE = EARLY      # 1980s
figures.EMBER = RECENT   # recent
figures.VISUALS = OUT

# fonts: Libre Franklin for all text; DejaVu Sans fills the two signs it lacks (subscript 2, arrow)
for ttf in ("LibreFranklin-Regular.ttf", "LibreFranklin-Bold.ttf"):
    font_manager.fontManager.addfont(str(FONTS / ttf))
plt.rcParams.update({
    "figure.facecolor": CARD, "axes.facecolor": CARD, "savefig.facecolor": CARD,
    "text.color": INK, "axes.labelcolor": INK,
    "xtick.color": INK_SOFT, "ytick.color": INK_SOFT, "axes.edgecolor": GRID,
    "font.family": ["Libre Franklin", "DejaVu Sans"],
})


def restyle_you_draw_it():
    """figures.py writes a few dark-site colours and the Georgia font straight into the
    interactive page; swap them for the story colours and font (plain text replacements)."""
    page = OUT / "fig_you_draw_it.html"
    html = page.read_text(encoding="utf-8")
    swaps = [
        ("Georgia, 'Times New Roman', serif", "'Libre Franklin', sans-serif"),  # chart font
        ('"bgcolor":"#12263d"', '"bgcolor":"#EEF1F2"'),                        # button background
        ("#e9f2f8", INK),                                                      # score text
        ("#f4a259", RECENT_INK),                                               # score number
        ("#9fb4c6", INK_SOFT),                                                 # score note
        ("rgba(142,202,230,0.07)", "rgba(0,114,178,0.07)"),                    # shaded 2000-2025 zone
    ]
    for old, new in swaps:
        html = html.replace(old, new)
    font_face = ("@font-face { font-family: 'Libre Franklin'; src: url('../fonts/LibreFranklin-Regular.ttf'); "
                 "font-weight: 400; }\n"
                 "@font-face { font-family: 'Libre Franklin'; src: url('../fonts/LibreFranklin-Bold.ttf'); "
                 "font-weight: 700; }\n")
    html = html.replace("<style>", "<style>\n" + font_face, 1)
    # phones: the story page gives the chart less room, so the title and buttons get a smaller font
    narrow = ("<script>\n"
              "(function () {\n"
              "  var gd = document.getElementById('you-draw-it-chart');\n"
              "  if (gd && gd.offsetWidth < 420) {\n"
              "    Plotly.relayout(gd, {'title.font.size': 15, 'updatemenus[0].font.size': 12, 'margin.l': 50});\n"
              "  }\n"
              "})();\n"
              "</script>\n")
    html = html.replace("</body>", narrow + "</body>", 1)
    page.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    print("why 1979: %.2f vs %.2f C per decade, %.0f%% of CO2 rise after 1979" % figures.figure_why_1979())
    print("days a year below 6 / above 15 million km2:",
          {k: tuple(round(float(v), 1) for v in c) for k, c in figures.figure_daily_distribution().items()})
    print("monthly change, % (Jan-Dec):", [round(float(v), 1) for v in figures.figure_monthly_loss()])
    figures.figure_relationships()
    figures.figure_you_draw_it()
    restyle_you_draw_it()
    figures.figure_cycle_animation()
    print("Saved the six story figures to", OUT)
