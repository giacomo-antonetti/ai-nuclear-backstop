"""Part 1 - How big is AI's electricity demand?

Two charts:
  1a. IEA scenarios for global data-centre electricity, 2024-2035.
  1b. Data centres in 2030 compared with the whole electricity demand of large countries.
"""
import matplotlib.pyplot as plt
import numpy as np
from data import owid_energy, inputs, FIGURES
import style


def scenario_paths(df):
    """IEA publishes only a few anchor years. We join them with constant annual growth
    between anchors (a straight line on a log scale), and say so on the chart."""
    paths = {}
    for name, g in df.groupby("scenario"):
        g = g.sort_values("year")
        years = np.arange(g.year.min(), g.year.max() + 1)
        values = np.exp(np.interp(years, g.year, np.log(g.twh)))
        paths[name] = (years, values)
    return paths


def chart_scenarios():
    df = inputs("iea_datacentre_scenarios")
    paths = scenario_paths(df)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    order = ["Lift-Off", "Base Case", "High Efficiency", "Headwinds"]
    colors = {"Base Case": style.COLORS["Nuclear"], "Lift-Off": style.COLORS["Gas"],
              "High Efficiency": style.COLORS["Wind"], "Headwinds": style.COLORS["Other"]}
    for name in order:
        years, values = paths[name]
        lw = 2.6 if name == "Base Case" else 2
        ax.plot(years, values, color=colors[name], lw=lw)
        ax.text(years[-1] + 0.25, values[-1], f"{name}  {values[-1]:,.0f} TWh",
                va="center", color=style.TEXT, fontsize=9)
    base = df[df.scenario == "Base Case"]
    ax.scatter(base.year, base.twh, color=colors["Base Case"], s=40, zorder=3,
               edgecolor="white", linewidth=1.5)
    for _, r in base.iterrows():
        if r.year < 2035:
            ax.annotate(f"{r.twh:,.0f}", (r.year, r.twh), textcoords="offset points",
                        xytext=(0, 9), ha="center", fontsize=9, color=style.TEXT)
    ax.set_xlim(2023.5, 2038.5)
    ax.set_ylim(0, 1900)
    ax.set_ylabel("TWh per year")
    ax.set_xticks(range(2024, 2036, 2))
    b = base.set_index("year").twh
    style.note(ax, f"Base Case: x{b[2030] / b[2024]:.1f} in six years,\nthen it slows down",
               xy=(2030, b[2030]), xytext=(2024.3, 1350))
    ax.set_title("Global data-centre electricity use, IEA scenarios to 2035")
    ax.text(0.99, 0.03, "dots = values published by the IEA; in between I assume constant growth",
            transform=ax.transAxes, ha="right", fontsize=8, color=style.TEXT_2)
    style.source(fig, "IEA, Energy and AI (2025).")
    fig.savefig(FIGURES / "1a_datacentre_scenarios.png")
    plt.close(fig)


def chart_country_comparison():
    owid = owid_energy()
    countries = ["Japan", "Germany", "France", "United Kingdom", "Italy", "Spain"]
    latest = owid[owid.country.isin(countries) & owid.electricity_demand.notna()]
    latest = latest.sort_values("year").groupby("country").tail(1)
    year = int(latest.year.max())
    rows = [(c, v) for c, v in zip(latest.country, latest.electricity_demand)]
    rows += [("Data centres 2024", 415), ("Data centres 2030 (IEA base)", 945)]
    rows.sort(key=lambda r: r[1])
    labels, values = zip(*rows)
    colors = [style.COLORS["Nuclear"] if l.startswith("Data") else "#c9c9c9" for l in labels]

    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.barh(labels, values, color=colors, height=0.62)
    for i, v in enumerate(values):
        ax.text(v + 12, i, f"{v:,.0f}", va="center", fontsize=9, color=style.TEXT)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlabel("TWh per year")
    ax.set_title(f"Data centres vs the electricity demand of whole countries ({year})")
    style.source(fig, f"IEA, Energy and AI (2025); Our World in Data / Ember, electricity demand {year}.")
    fig.savefig(FIGURES / "1b_datacentres_vs_countries.png")
    plt.close(fig)
    return dict(rows)


def run():
    style.apply()
    chart_scenarios()
    return chart_country_comparison()


if __name__ == "__main__":
    print(run())
