"""Part 3 - What does firm, clean power cost? A small LCOE / NPV model.

LCOE (levelized cost of electricity) is the constant price per MWh at which a plant's
NPV is exactly zero. It spreads the up-front investment over every MWh produced.

    LCOE = (capex_at_start * CRF + fixed O&M) / MWh per kW per year  +  variable O&M + fuel

    CRF (capital recovery factor) = r(1+r)^n / ((1+r)^n - 1)   turns a lump sum into an annual payment.

Capital is spent during construction, so we also add interest during construction:
the longer the build, the more interest piles up before the first MWh is sold.
That is why the discount rate (cost of capital) matters so much for nuclear.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from data import inputs, FIGURES
import style

HOURS = 8760
GAS_T_CO2_PER_MWH = 6370 * 53.07 / 1e6   # heat rate (Btu/kWh) x EPA emission factor (kg/MMBtu) -> t/MWh
CARBON_PRICE = 80                         # $/t CO2, roughly the EU ETS price level

# Battery from EIA AEO2023 (1,270 $/kW and 45.76 $/kW-yr), assuming 4-hour duration.
BATTERY_USD_PER_KWH = 1270 / 4
BATTERY_FOM_PER_KWH = 45.76 / 4
BATTERY_LIFE = 15
ROUND_TRIP = 0.85

# Average cost overrun of 180 nuclear projects: +117% (Sovacool, Gilbert & Nugent 2014; thesis ch. 4.1).
NUCLEAR_OVERRUN = 1.17


def crf(r, n):
    return r * (1 + r) ** n / ((1 + r) ** n - 1)


def capex_at_start(capex, r, build_years):
    """Capex spent evenly during construction (mid-year), carried forward at rate r
    to the day the plant starts operating."""
    years = np.arange(build_years)
    return capex * np.mean((1 + r) ** (build_years - years - 0.5))


def lcoe(t, r):
    """t: one row of technology_costs.csv; r: discount rate (WACC). Returns $/MWh."""
    capital = capex_at_start(t.capex_usd_per_kw, r, t.build_years) * crf(r, t.life_years)
    mwh_per_kw = HOURS * t.capacity_factor / 1000
    return (capital + t.fixed_om_usd_per_kw_yr) / mwh_per_kw + t.variable_om_usd_per_mwh + t.fuel_usd_per_mwh


def npv_per_kw(t, price, r):
    """NPV (in $ per kW, valued at start of operation) of selling all output at `price` $/MWh."""
    margin = (price - t.variable_om_usd_per_mwh - t.fuel_usd_per_mwh) * HOURS * t.capacity_factor / 1000
    annual_cash = margin - t.fixed_om_usd_per_kw_yr
    annuity = (1 - (1 + r) ** -t.life_years) / r       # present value of 1 $/year for n years
    return annual_cash * annuity - capex_at_start(t.capex_usd_per_kw, r, t.build_years)


def solar_storage_247(costs, r):
    """Optimistic lower bound for 1 kW of flat, 24/7 output from solar + batteries.
    Sun covers ~8 hours directly; batteries cover the other 16 (with 15% round-trip losses).
    Ignores cloudy days and winter, which in reality need much more storage or backup."""
    pv = costs.set_index("technology").loc["Solar PV (not firm)"]
    battery_kwh = 16
    pv_kwh_per_day = 8 + battery_kwh / ROUND_TRIP
    pv_kw = pv_kwh_per_day / (24 * pv.capacity_factor)
    pv_annual = (capex_at_start(pv.capex_usd_per_kw, r, pv.build_years) * crf(r, pv.life_years)
                 + pv.fixed_om_usd_per_kw_yr) * pv_kw
    batt_annual = battery_kwh * (BATTERY_USD_PER_KWH * crf(r, BATTERY_LIFE) + BATTERY_FOM_PER_KWH)
    return (pv_annual + batt_annual) / (HOURS / 1000), pv_kw


def lcoe_table(r):
    costs = inputs("technology_costs")
    out = {}
    for _, t in costs.iterrows():
        out[t.technology] = lcoe(t, r)
    gas = out["Gas combined cycle"]
    out[f"Gas combined cycle + ${CARBON_PRICE}/t CO2"] = gas + CARBON_PRICE * GAS_T_CO2_PER_MWH
    out["Solar + batteries, 24/7 (lower bound)"] = solar_storage_247(costs, r)[0]
    return pd.Series(out)


def check_lcoe_equals_breakeven(r=0.07):
    """Sanity check: at a price equal to the LCOE, NPV must be ~0."""
    costs = inputs("technology_costs")
    for _, t in costs.iterrows():
        assert abs(npv_per_kw(t, lcoe(t, r), r)) < 1e-6, t.technology


def new_nuclear_with_overrun(r=0.07):
    """LCOE of a new large reactor if the capex ends up like the historical average (+117%).
    Only the cost changes here; the longer build time is ignored, so this is still kind to nuclear."""
    t = inputs("technology_costs").set_index("technology").loc["New large nuclear"].copy()
    t["capex_usd_per_kw"] = t.capex_usd_per_kw * (1 + NUCLEAR_OVERRUN)
    return lcoe(t, r)


def breakeven_carbon_price(technology, r=0.07):
    """Carbon price ($/t CO2) at which gas costs the same per MWh as `technology`.
    In the thesis (ch. 2.2) this is the 'shadow cost' that makes the backstop competitive."""
    s = lcoe_table(r)
    return (s[technology] - s["Gas combined cycle"]) / GAS_T_CO2_PER_MWH


FIRM = {"Nuclear restart", "New large nuclear", "Small modular reactor", "Gas combined cycle",
        f"Gas combined cycle + ${CARBON_PRICE}/t CO2", "Solar + batteries, 24/7 (lower bound)"}
COLOR = {
    "Nuclear restart": style.COLORS["Nuclear"],
    "New large nuclear": style.COLORS["Nuclear"],
    "Small modular reactor": style.COLORS["Nuclear"],
    "Gas combined cycle": style.COLORS["Gas"],
    f"Gas combined cycle + ${CARBON_PRICE}/t CO2": style.COLORS["Gas"],
    "Solar PV (not firm)": style.COLORS["Solar"],
    "Solar + batteries, 24/7 (lower bound)": style.COLORS["Solar"],
}


def chart_lcoe_bars(r=0.07):
    s = lcoe_table(r).sort_values()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for i, (name, v) in enumerate(s.items()):
        firm = name in FIRM
        ax.barh(i, v, color=COLOR[name] if firm else "white", edgecolor=COLOR[name],
                hatch=None if firm else "///", linewidth=1.5, height=0.62)
        ax.text(v + 2, i, f"${v:,.0f}", va="center", fontsize=9, color=style.TEXT)
    # what a new reactor would cost with the average historical overrun
    i_new = list(s.index).index("New large nuclear")
    over = new_nuclear_with_overrun(r)
    ax.barh(i_new, over - s["New large nuclear"], left=s["New large nuclear"], color="none",
            edgecolor=style.COLORS["Nuclear"], linestyle="--", linewidth=1, height=0.62)
    ax.text(over + 2, i_new, f"${over:,.0f}", va="center", fontsize=9, color=style.TEXT_2)
    style.note(ax, f"with the average overrun of past\nprojects (+{NUCLEAR_OVERRUN:.0%} capex)",
               xy=(over - 12, i_new - 0.33), xytext=(over - 78, i_new - 2.3))
    ax.set_yticks(range(len(s)), s.index)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlabel("Levelized cost, $ per MWh (2022 dollars)")
    ax.set_title(f"Cost per MWh (LCOE) at a {r:.0%} cost of capital")
    style.source(fig, "Model in src/part3_lcoe.py; inputs from US EIA AEO2023 and Constellation (Crane restart).")
    fig.savefig(FIGURES / "3a_lcoe_comparison.png")
    plt.close(fig)
    return s


def chart_wacc_sensitivity():
    rates = np.linspace(0.03, 0.12, 19)
    names = ["New large nuclear", "Small modular reactor", "Solar + batteries, 24/7 (lower bound)",
             "Gas combined cycle", "Nuclear restart"]
    colors = {"New large nuclear": style.COLORS["Nuclear"], "Small modular reactor": "#7d6aa8",
              "Solar + batteries, 24/7 (lower bound)": style.COLORS["Solar"],
              "Gas combined cycle": style.COLORS["Gas"], "Nuclear restart": style.COLORS["Wind"]}
    table = pd.DataFrame({r: lcoe_table(r) for r in rates}).T
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for n in names:
        ax.plot(rates * 100, table[n], color=colors[n])
        ax.text(12.2, table[n].iloc[-1], f"{n.replace(', 24/7 (lower bound)', ' 24/7')}  ${table[n].iloc[-1]:,.0f}",
                va="center", fontsize=9, color=style.TEXT)
    ax.set_xlim(3, 17.5)
    ax.set_xticks(range(3, 13))
    ax.set_xlabel("Cost of capital (WACC), %")
    ax.set_ylabel("$ per MWh")
    ax.set_ylim(0, None)
    ax.axvline(7, color=style.TEXT_2, lw=0.8, ls=":")
    ax.text(7.1, 6, "7% = the rate used in chart 3a", fontsize=8, color=style.TEXT_2)
    ax.set_title("Same model, different cost of capital")
    style.source(fig, "Model in src/part3_lcoe.py; inputs from US EIA AEO2023.")
    fig.savefig(FIGURES / "3b_lcoe_vs_wacc.png")
    plt.close(fig)
    return table


def run():
    style.apply()
    check_lcoe_equals_breakeven()
    s = chart_lcoe_bars()
    t = chart_wacc_sensitivity()
    print(f"New large nuclear with a +{NUCLEAR_OVERRUN:.0%} capex overrun: ${new_nuclear_with_overrun():.0f}/MWh")
    for name in ("Nuclear restart", "New large nuclear"):
        print(f"Carbon price at which gas costs as much as {name}: ${breakeven_carbon_price(name):.0f}/t CO2")
    return s.round(0), t.loc[[t.index[0], t.index[-1]]].round(0)


if __name__ == "__main__":
    for x in run():
        print(x, "\n")
