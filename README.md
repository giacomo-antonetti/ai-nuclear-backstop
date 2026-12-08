# AI Power Demand & the Nuclear Backstop

**Can the electricity demand of AI data centres explain the return of nuclear power, and can nuclear arrive in time?**

A small Python analysis built on public data (IEA, US EIA, Our World in Data / Ember) and company announcements. It turns the argument of my bachelor's thesis (*L'intelligenza artificiale come driver della domanda energetica: il ritorno del nucleare come backstop technology*, LUISS, 2026) into numbers and charts.

## Key findings

1. **Demand is large and fast.** Global data-centre electricity is set to grow from ~415 TWh (2024) to ~945 TWh (2030) in the IEA Base Case, roughly the whole electricity demand of Japan.
2. **Data centres need firm power.** US nuclear plants run at ~91% capacity factor, solar at ~24%. Delivering 1 MW of round-the-clock power takes 1.1 MW of nuclear but more than 4 MW of solar *before* any storage.
3. **Restarts are the cheapest clean 24/7 option; new nuclear is a bet on cheap capital.** At a 7% cost of capital, restarting a closed reactor costs ~$50/MWh, a new large reactor ~$114/MWh and an SMR ~$118/MWh. Even an optimistic solar + battery 24/7 setup costs ~$160/MWh. Moving the cost of capital from 4% to 10% roughly doubles the cost of new nuclear and SMRs, but raises gas by only ~27%.
4. **Nuclear cannot close the gap before 2035.** Announced Big Tech deals that add new supply (~6.7 GW) would cover only ~9% of the growth in US data-centre demand by 2030 and ~15% by 2035, even if every project is on schedule. Another ~3 GW of deals only re-contract plants that already run, adding nothing to the grid. The gap is filled mostly by gas and renewables.

**So what:** nuclear is the long-run *backstop technology* for clean baseload, but in the short run the binding constraint is time, not price. That explains why tech companies pay a premium for the few assets that are available now (restarts and existing plants) while they place long-dated options on SMRs.

## The charts

| | |
|---|---|
| ![](figures/1a_datacentre_scenarios.png) | ![](figures/1b_datacentres_vs_countries.png) |
| ![](figures/2a_capacity_factors.png) | ![](figures/2b_capacity_needed.png) |
| ![](figures/3a_lcoe_comparison.png) | ![](figures/3b_lcoe_vs_wacc.png) |
| ![](figures/4b_nuclear_deals.png) | ![](figures/4a_timing_gap.png) |

## How it works

| Part | Question | Method | Script |
|---|---|---|---|
| 1 | How big is AI's electricity demand? | IEA scenarios; comparison with national demand | `src/part1_demand.py` |
| 2 | Why baseload? | US capacity factors; MW needed per MW of average output (1 / capacity factor) | `src/part2_baseload.py` |
| 3 | What does firm, clean power cost? | LCOE and NPV model with interest during construction; sensitivity to the cost of capital | `src/part3_lcoe.py` |
| 4 | Can nuclear arrive in time? | Announced deals converted to TWh by start year, against US demand growth; on-schedule vs. delayed case | `src/part4_gap.py` |

**LCOE in one line.** LCOE is the constant price per MWh at which a plant's NPV is zero:

```
LCOE = (capex at start of operation × CRF + fixed O&M) / MWh per kW-year + variable O&M + fuel
CRF  = r(1+r)^n / ((1+r)^n − 1)
```

Capex is spent evenly over the build period and carried forward at the cost of capital, so long builds pay more interest before the first MWh is sold. The code checks that NPV is zero at a price equal to the LCOE.

## Run it

```bash
pip install -r requirements.txt
python run_all.py                 # downloads OWID data once, rebuilds every chart in figures/
jupyter notebook notebooks/analysis.ipynb
```

## Data

| Data | Source | File |
|---|---|---|
| National electricity demand | Our World in Data energy dataset (from Ember / Energy Institute), downloaded at run time | `data/raw/` |
| Data-centre electricity scenarios | IEA, *Energy and AI* (2025) | `data/inputs/iea_datacentre_*.csv` |
| Capacity factors, 2015-2025 | US EIA, *Electric Power Annual*, Tables 4.08.A and 4.08.B | `data/inputs/eia_capacity_factors.csv` |
| Capital and operating costs | US EIA, *AEO2023 Cost and Performance Characteristics* (2022 $); Crane restart capex from Constellation (~$1.6bn for 835 MW) | `data/inputs/technology_costs.csv` |
| Nuclear deals by tech companies | Company announcements and trade press, 2024-2026 | `data/inputs/nuclear_tech_deals.csv` |

Every hand-collected row carries its source in the CSV.

## Assumptions and limits

- IEA publishes few anchor years; values in between are joined at constant growth. US demand after 2030 grows at the global Base Case rate (an assumption, not an IEA figure).
- Cost inputs are US averages from one source (EIA AEO2023, 2022 dollars). Real first-of-a-kind projects have cost much more: Vogtle 3 & 4 came in well above these numbers.
- The solar + battery case is a deliberate lower bound: 16 hours of storage per day, no cloudy days, no winter shortfall.
- Gas costs assume $3.5/MMBtu fuel; the carbon case adds $80/t CO2.
- "Typical delays" adds 1 year to restarts and uprates and 3 years to new reactors and SMRs, a stylised assumption.
- Deal sizes and dates are as announced; several are options or early-stage agreements, not firm contracts.

## Author

Giacomo Antonetti, MSc Data Science and Management, LUISS Guido Carli.
