"""Website versions of the six figures -> visuals/.

Run:  python scripts/story_figures.py
Re-uses scripts/figures.py unchanged: we import it as a module, swap its dark colours for the
light story palette and its fonts for the story font, then call its six figure functions.
Needs data/processed (committed) and data/raw (python scripts/download_data.py).
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager, patheffects
from matplotlib.collections import PathCollection
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.text import Text

import figures  # scripts/figures.py (same folder; unchanged)

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
OUT = ROOT / "visuals"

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


def is_orange(colour):
    try:
        return all(abs(a - b) < 0.01 for a, b in zip(to_rgb(colour), to_rgb(RECENT)))
    except (ValueError, TypeError):
        return False


def strengthen_orange(fig):
    """Contrast on the white card (WCAG asks 3:1 for chart marks, 4.5:1 for small text).
    The Okabe-Ito orange #E69F00 reaches only 2.3:1 on white, so, without changing the orange itself:
    orange lines get a thin dark-orange edge, orange dots and box outlines become dark orange
    (RECENT_INK, 5.0:1), and orange text becomes dark orange. Blue (#0072B2) already has 5.2:1."""
    for obj in fig.findobj():
        if isinstance(obj, Text):
            if is_orange(obj.get_color()):
                obj.set_color(RECENT_INK)
            box = obj.get_bbox_patch()                                     # the frame around a note
            if box is not None and is_orange(box.get_edgecolor()):
                box.set_edgecolor(RECENT_INK)
        elif isinstance(obj, Line2D) and is_orange(obj.get_color()):
            lw = obj.get_linewidth()
            obj.set_path_effects([patheffects.Stroke(linewidth=lw + 1.6, foreground=RECENT_INK),
                                  patheffects.Normal()])
            if obj.get_marker() not in (None, "None", ""):
                obj.set_markeredgecolor(RECENT_INK)
        elif isinstance(obj, PathCollection) and len(obj.get_facecolor()) and is_orange(obj.get_facecolor()[0]):
            obj.set_edgecolor(RECENT_INK)                                  # scatter dots
        elif isinstance(obj, Patch) and is_orange(obj.get_edgecolor()):
            if obj.get_fill() and is_orange(obj.get_facecolor()):
                obj.set_edgecolor(RECENT_INK)                              # filled orange box: dark outline
            elif not obj.get_fill():
                obj.set_path_effects([patheffects.Stroke(linewidth=obj.get_linewidth() + 1.6,
                                                         foreground=RECENT_INK), patheffects.Normal()])
            else:
                obj.set_edgecolor(RECENT_INK)                              # e.g. the box around a note


# every figure (and every frame of the animation) passes through savefig: strengthen the orange there
_savefig = Figure.savefig


def savefig_with_contrast(fig, *args, **kwargs):
    strengthen_orange(fig)
    return _savefig(fig, *args, **kwargs)


Figure.savefig = savefig_with_contrast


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
        # contrast: the orange "what happened" line keeps its colour, its dots get a dark-orange edge;
        # the orange notes (arrow and text) become dark orange (5.0:1 on white)
        ('"line":{"color":"#E69F00","width":3},"marker":{"size":6}',
         '"line":{"color":"#E69F00","width":3.5},"marker":{"size":7,"line":{"color":"' + RECENT_INK + '","width":1.5}}'),
        ('"arrowcolor":"#E69F00"', '"arrowcolor":"' + RECENT_INK + '"'),
        ('"font":{"color":"#E69F00"', '"font":{"color":"' + RECENT_INK + '"'),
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
