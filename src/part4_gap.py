"""Part 4 - The timing gap, 2025-2035.

How much of the growth in US data-centre demand can the nuclear deals signed by
Big Tech actually cover, and when?

Key distinction (thesis, ch. 3.2): restarts, uprates and new reactors ADD supply.
A PPA with a plant that is already running only moves existing power from the grid
to one buyer: it adds nothing to the system.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from data import inputs, FIGURES
import style

YEARS = np.arange(2024, 2036)
NUCLEAR_CF = 0.93
DELAY_YEARS = {"Restart": 1, "Uprate": 1, "SMR": 3, "Advanced reactor": 3}  # for the 'delayed' case


def us_demand_growth():
    """Extra US data-centre demand vs 2024, TWh. IEA Base Case gives 2024 and 2030;
    after 2030 we apply the global Base Case growth rate for 2030-2035 (an assumption)."""
    reg = inputs("iea_datacentre_regions").set_index("region").loc["United States"]
    g1 = (reg.twh_2030 / reg.twh_2024) ** (1 / 6) - 1
    g2 = (1200 / 945) ** (1 / 5) - 1
    level = [reg.twh_2024 * (1 + g1) ** min(y - 2024, 6) * (1 + g2) ** max(y - 2030, 0) for y in YEARS]
    return pd.Series(np.array(level) - reg.twh_2024, index=YEARS)


def nuclear_supply(deals, delayed=False):
    """TWh per year from new-supply deals, counted from the year they come online."""
    supply = pd.Series(0.0, index=YEARS)
    for _, d in deals[deals.adds_new_supply == "yes"].iterrows():
        start = d.online_year + (DELAY_YEARS.get(d.type, 0) if delayed else 0)
        supply[supply.index >= start] += d.mw * 8760 * NUCLEAR_CF / 1e6
    return supply


def chart_gap():
    deals = inputs("nuclear_tech_deals")
    demand = us_demand_growth()
    on_time = nuclear_supply(deals)
    delayed = nuclear_supply(deals, delayed=True)

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.fill_between(YEARS, on_time, demand, where=demand >= on_time, color="#ececec", step=None)
    ax.plot(YEARS, demand, color=style.TEXT, lw=2.4)
    ax.plot(YEARS, on_time, color=style.COLORS["Nuclear"])
    ax.plot(YEARS, delayed, color=style.COLORS["Nuclear"], ls="--")
    ax.text(2035.2, demand.iloc[-1], f"Extra US data-centre demand  {demand.iloc[-1]:,.0f} TWh", va="center", fontsize=9)
    ax.text(2035.2, on_time.iloc[-1] + 8, f"New nuclear, on schedule  {on_time.iloc[-1]:,.0f} TWh", va="center", fontsize=9)
    ax.text(2035.2, delayed.iloc[-1] - 8, f"New nuclear, typical delays  {delayed.iloc[-1]:,.0f} TWh", va="center", fontsize=9)
    mid = 2031
    ax.text(mid, (demand[mid] + on_time[mid]) / 2, "Gap filled mostly by gas\nand renewables",
            ha="center", va="center", fontsize=9.5, color=style.TEXT_2)
    ax.set_xlim(2024, 2040.5)
    ax.set_xticks(range(2024, 2036, 2))
    ax.set_ylabel("TWh per year, above 2024 level")
    ax.set_ylim(0, None)
    ax.set_title("Big Tech's nuclear deals cover a small slice of new demand")
    style.subtitle(ax, "Growth in US data-centre demand vs. output of announced restarts, uprates and new reactors")
    style.source(fig, "IEA Energy and AI (2025) Base Case, extended after 2030 at the global growth rate; "
                      "company announcements (data/inputs/nuclear_tech_deals.csv).")
    fig.savefig(FIGURES / "4a_timing_gap.png")
    plt.close(fig)
    return pd.DataFrame({"demand_growth": demand, "nuclear_on_time": on_time, "nuclear_delayed": delayed}).round(0)


def chart_deals():
    deals = inputs("nuclear_tech_deals").copy()
    deals["label"] = deals.buyer + " - " + deals.asset
    deals = deals.sort_values(["adds_new_supply", "online_year"], ascending=[False, False])
    fig, ax = plt.subplots(figsize=(8, 5.2))
    for i, (_, d) in enumerate(deals.iterrows()):
        new = d.adds_new_supply == "yes"
        ax.barh(i, d.mw, color=style.COLORS["Nuclear"] if new else "white",
                edgecolor=style.COLORS["Nuclear"] if new else style.COLORS["Other"],
                hatch=None if new else "///", linewidth=1.5, height=0.62)
        ax.text(d.mw + 30, i, f"{d.mw:,} MW · {d.type} · {d.online_year}", va="center", fontsize=8.5)
    ax.set_yticks(range(len(deals)), deals.label, fontsize=8.5)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlim(0, 3300)
    ax.set_xlabel("MW")
    new_total = deals[deals.adds_new_supply == "yes"].mw.sum()
    old_total = deals[deals.adds_new_supply == "no"].mw.sum()
    ax.set_title("Most announced capacity arrives after 2030")
    style.subtitle(ax, f"Nuclear deals by Big Tech. Solid = new supply ({new_total:,} MW); "
                       f"hatched = existing plants re-contracted ({old_total:,} MW).")
    style.source(fig, "Company announcements, 2024-2026; year = expected first full year of output.")
    fig.savefig(FIGURES / "4b_nuclear_deals.png")
    plt.close(fig)


def run():
    style.apply()
    chart_deals()
    return chart_gap()


if __name__ == "__main__":
    print(run())
