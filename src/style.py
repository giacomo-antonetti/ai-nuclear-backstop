"""Chart style shared by all the figures. Kept close to plain matplotlib on purpose."""
import matplotlib.pyplot as plt

# One colour per technology, the same in every chart.
COLORS = {
    "Nuclear": "#2b6ca3",
    "Gas": "#c8553d",
    "Wind": "#4f9d69",
    "Solar": "#e0a526",
    "Other": "#8a8a8a",
}
TEXT = "#222222"
TEXT_2 = "#555555"
GRID = "#dddddd"


def apply():
    plt.rcParams.update({
        "savefig.dpi": 160,
        "savefig.bbox": "tight",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titlelocation": "left",
        "axes.titlepad": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRID,
        "grid.linestyle": ":",
        "legend.frameon": False,
    })


def note(ax, text, xy, xytext, **kw):
    """A short comment with an arrow pointing at the thing I want the reader to look at."""
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=9, color=TEXT_2, style="italic",
                arrowprops=dict(arrowstyle="->", color=TEXT_2, lw=0.8), **kw)


def source(fig, text):
    fig.text(0.01, -0.02, "Source: " + text, color=TEXT_2, fontsize=7.5, ha="left", va="top")
