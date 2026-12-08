"""Part 2 - Why data centres want baseload power.

A data centre runs 24/7. The capacity factor (actual output / maximum possible output)
tells us how much of the year a plant really produces.
  2a. US capacity factors by technology, 2015-2025.
  2b. How many MW you must build to deliver, on average, 1 MW of round-the-clock power.
"""
import matplotlib.pyplot as plt
from data import inputs, FIGURES
import style

SERIES = {  # column in the EIA table -> (label, colour)
    "Nuclear": ("Nuclear", style.COLORS["Nuclear"]),
    "Natural gas combined cycle": ("Gas combined cycle", style.COLORS["Gas"]),
    "Wind": ("Wind", style.COLORS["Wind"]),
    "Solar PV": ("Solar PV", style.COLORS["Solar"]),
}


def chart_capacity_factors(cf):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for col, (label, color) in SERIES.items():
        ax.plot(cf.year, cf[col], color=color, marker="o", markersize=4)
        last = cf[col].iloc[-1]
        ax.text(cf.year.iloc[-1] + 0.25, last, f"{label}  {last:.0f}%", va="center",
                fontsize=9, color=style.TEXT)
    ax.set_ylim(0, 100)
    ax.set_xlim(2014.5, 2028.3)
    ax.set_xticks(range(2015, 2026, 2))
    ax.set_ylabel("Capacity factor, %")
    ax.set_title("Nuclear runs more than 90% of the year; solar about a quarter")
    style.subtitle(ax, "Average annual capacity factor of US utility-scale plants")
    style.source(fig, "US EIA, Electric Power Annual, Tables 4.08.A and 4.08.B (2025 partly provisional).")
    fig.savefig(FIGURES / "2a_capacity_factors.png")
    plt.close(fig)


def chart_capacity_needed(cf):
    """MW to build for 1 MW of average output = 1 / capacity factor (5-year average).
    For wind and solar this is a lower bound: average output is not the same as
    output at night or on a windless day, which needs storage on top."""
    recent = cf.tail(5)
    rows = []
    for col, (label, color) in SERIES.items():
        factor = recent[col].mean() / 100
        rows.append((label, 1 / factor, color))
    fig, ax = plt.subplots(figsize=(8, 3.8))
    labels = [r[0] for r in rows][::-1]
    values = [r[1] for r in rows][::-1]
    colors = [r[2] for r in rows][::-1]
    ax.barh(labels, values, color=colors, height=0.6)
    for i, v in enumerate(values):
        ax.text(v + 0.05, i, f"{v:.1f} MW", va="center", fontsize=9, color=style.TEXT)
    ax.axvline(1, color=style.TEXT_2, lw=1, ls="--")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlabel("MW of installed capacity per 1 MW of average output")
    ax.set_title("To match 1 MW of nuclear output you need over 4 MW of solar")
    style.subtitle(ax, "Before any storage: solar and wind still produce nothing at night or without wind")
    style.source(fig, "Calculated from US EIA capacity factors, 2021-2025 average.")
    fig.savefig(FIGURES / "2b_capacity_needed.png")
    plt.close(fig)
    return {r[0]: round(r[1], 2) for r in rows}


def run():
    style.apply()
    cf = inputs("eia_capacity_factors")
    chart_capacity_factors(cf)
    return chart_capacity_needed(cf)


if __name__ == "__main__":
    print(run())
