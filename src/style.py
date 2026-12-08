"""Shared chart style: one palette, one look, for every figure."""
import matplotlib.pyplot as plt

# Fixed colour per technology, so the same source always has the same colour.
COLORS = {
    "Nuclear": "#257de0",       # blue
    "Gas": "#f47230",           # orange
    "Wind": "#00b894",          # aqua
    "Solar": "#f2a600",         # yellow
    "Other": "#9c9c9c",         # neutral grey
}
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"


def apply():
    plt.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "font.size": 10,
        "font.family": "DejaVu Sans",
        "axes.edgecolor": GRID,
        "axes.labelcolor": TEXT_2,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 26,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": TEXT_2,
        "ytick.color": TEXT_2,
        "lines.linewidth": 2,
        "legend.frameon": False,
    })


def subtitle(ax, text):
    """Grey line under the title: the 'so what' of the chart."""
    ax.text(0, 1.025, text, transform=ax.transAxes, color=TEXT_2, fontsize=9.5, va="bottom")


def source(fig, text):
    fig.text(0.01, -0.02, "Source: " + text, color=TEXT_2, fontsize=8, ha="left", va="top")
