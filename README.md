# AI power demand and the nuclear backstop

My bachelor's thesis at LUISS (*L'intelligenza artificiale come driver della domanda energetica: il ritorno del nucleare come backstop technology*, 2026) asked whether the electricity demand of AI data centres can explain why nuclear power is coming back. In the conclusions I wrote that the work was mostly qualitative: I used Hotelling, the backstop technology, NPV and LCOE to read the phenomenon, but I never estimated anything.

This repo is my attempt to fix that. I took the four steps of the thesis argument and tried to put a number on each one, using public data (IEA, US EIA, Our World in Data) and the deals announced by the companies. It is a small project in Python, with pandas and matplotlib, and nothing in it is more complicated than a discounted cash flow.

## The short version

Data centres are becoming a very large and very steady consumer of electricity. Steady demand is best served by plants that run all the time, and among the clean ones nuclear is the only mature option. So far the thesis and the numbers agree.

Where the numbers add something is on cost and timing. Restarting a closed reactor is cheap (about $50/MWh in my model), but there are only a handful of reactors to restart. A new reactor costs more than twice as much, and a lot more if the build goes the way past builds have gone. And whatever the cost, the new plants arrive late: the deals that add new supply cover about 9% of the extra US data-centre demand in 2030 and 15% in 2035.

My reading is that nuclear really is the backstop for clean baseload, but only in the long run. Until the mid 2030s the constraint is time, not price, and the gap gets filled by gas and renewables.

## 1. How big is the demand?

![](figures/1a_datacentre_scenarios.png)

The IEA Base Case goes from 415 TWh in 2024 to 945 TWh in 2030. To give an idea of the size, that is close to what Japan consumes in a year and about three times Italy.

![](figures/1b_datacentres_vs_countries.png)

What I find more interesting than the central number is the spread: in 2035 the scenarios go from 700 to 1,700 TWh. In the thesis (ch. 4.2) I used the Jevons paradox to argue that more efficient AI models will not reduce consumption, because cheaper AI gets used much more. I still think that is the most likely outcome, but this chart is a reminder that anyone signing a 20-year contract today is betting on a number nobody knows.

## 2. Why nuclear and not just more solar?

![](figures/2a_capacity_factors.png)

A data centre runs day and night, so what matters is how many hours a year a plant actually produces. US nuclear plants have stayed above 90% for the whole decade, solar is around 24%.

![](figures/2b_capacity_needed.png)

Dividing 1 by the capacity factor gives the MW you have to build for each MW of average output: 1.1 for nuclear, 4.2 for solar. This is a simplification that favours solar, because an average says nothing about the night. That is why in part 3 I added a rough solar + battery case.

## 3. What does it cost?

I built a small LCOE model. The LCOE is the constant price per MWh at which the NPV of a plant is zero:

```
LCOE = (capex at start of operation × CRF + fixed O&M) / MWh per kW-year + variable O&M + fuel
CRF  = r(1+r)^n / ((1+r)^n − 1)
```

Capex is spent evenly during construction and carried forward at the cost of capital, so a plant that takes six years to build pays interest for six years before selling anything. The code checks that NPV is zero when the price equals the LCOE.

![](figures/3a_lcoe_comparison.png)

Three things I take from this chart.

**The restart is cheap because someone else already paid for the plant.** The Crane restart costs about $1.6bn for 835 MW, a quarter of the cost per kW of a new reactor. This matches what I wrote in the thesis conclusions: so far the market has proved the economics of *existing* nuclear, not of new nuclear. The catch is that closed reactors in good enough condition are very few.

**The carbon constraint is what makes nuclear competitive, and I can now say by how much.** In the thesis (ch. 2.2) I argued that nuclear reaches the backstop price not because gas runs out, but because climate commitments put a shadow cost on gas. In the model, gas costs the same as a restart with a carbon price of about $28/t, which is below the EU ETS. To match a new reactor the carbon price would have to be about $219/t. So a company that pays for new nuclear is not choosing the cheapest clean option on paper. It is paying a premium for power that is both carbon-free and always on.

**$114/MWh for new nuclear is probably too kind.** It uses the EIA cost estimate. In ch. 4.1 of the thesis I cited the study by Sovacool, Gilbert and Nugent (2014): out of 180 nuclear projects, 175 went over budget, by 117% on average. If I apply that overrun to the capex, the LCOE goes to about $218/MWh (the dashed bar). I did not change the build time, which would make it worse.

![](figures/3b_lcoe_vs_wacc.png)

Going from a 4% to a 10% cost of capital, new nuclear goes from about $80 to $158/MWh, while gas goes from $36 to $46. For a plant that is almost all upfront investment, the interest rate matters more than anything else. I think this is the real economic content of the Big Tech deals (thesis ch. 3.2): a 20-year contract with a buyer like Microsoft or Meta removes the revenue risk, the project can be financed at a lower rate, and the lower rate cuts the cost more than any engineering improvement could. The same logic explains why government loan guarantees matter so much.

## 4. Does it arrive in time?

![](figures/4b_nuclear_deals.png)

I collected the announced deals in a CSV, each row with its source. The first thing I had to do was separate them in two groups. Restarts, uprates and new reactors add electricity to the system. A contract with a plant that is already running (Clinton, Susquehanna, the Vistra plants in Ohio) does not: the same MWh just change buyer. Those are about 5.1 GW out of 11.8 GW, so the headline numbers in the press overstate what is really being added.

![](figures/4a_timing_gap.png)

Then I converted the new-supply deals into TWh from the year they are expected to start and compared them with the growth of US data-centre demand. Even if every project is on schedule, they cover 9% of the extra demand in 2030 and 15% in 2035. With delays of the kind nuclear usually has, less than 10% in 2035.

This is the point of the thesis I feel most confident about after doing the numbers (ch. 4.3): the mismatch is about timing. Demand grows in a few years, a new reactor takes five to ten. In the meantime the firm capacity that can be built fast is gas, so in the short run the AI boom may increase emissions while it finances the long-run clean option.

## What I am less sure about

- The cost inputs are US averages from one source (EIA AEO2023, in 2022 dollars). Vogtle 3 and 4 ended up at about $35bn against a budget of $14bn, so real projects can be far from these averages. The restart number comes from one project (Crane) and I assumed operating costs similar to the existing fleet.
- For SMRs there is no commercial plant yet in the US, so the $118/MWh is an estimate of something that does not exist. The first US project (NuScale in Utah) was cancelled in 2023.
- The solar + battery case is deliberately optimistic: 16 hours of storage, no cloudy days, no winter. It is a lower bound, and battery costs are falling fast, so this comparison may age badly.
- The IEA figure I use for US data-centre demand stops at 2030. After that I applied the global growth rate, which is my assumption and not an IEA figure.
- The "typical delays" case adds 1 year to restarts and uprates and 3 years to new reactors. It is a round assumption to show the direction, not an estimate.
- Several deals are options or early agreements ("up to", "as early as"). I took sizes and dates as announced, which is the best case for nuclear. The largest single item, Meta's 2.1 GW of extra Natrium units, is only a right to buy.
- I only look at the US, where the phenomenon is most advanced. Europe has a different market design and I have not tried to model it.
- I compare costs per MWh, but I do not know the prices in the contracts, which are confidential. So I cannot measure the premium Big Tech is really paying, only argue that there must be one.

If I had more time, the next thing I would do is replace the "typical delays" assumption with the actual track record of each type of project, and repeat part 4 for Europe.

## Run it

```bash
pip install -r requirements.txt
python run_all.py
```

This downloads the Our World in Data file once and rebuilds all the charts in `figures/`. `notebooks/analysis.ipynb` goes through the same steps with the tables.

The code is in `src/`, one file per part (`part1_demand.py`, `part2_baseload.py`, `part3_lcoe.py`, `part4_gap.py`). The small tables I collected by hand are in `data/inputs/`, with the source written next to each row:

- IEA, *Energy and AI* (2025) for the data-centre scenarios
- US EIA, *Electric Power Annual*, tables 4.08.A and 4.08.B, for capacity factors
- US EIA, *AEO2023 Cost and Performance Characteristics*, for costs; Constellation for the Crane restart
- company announcements and trade press, 2024-2026, for the deals
- Our World in Data (Ember / Energy Institute) for national electricity demand

Giacomo Antonetti, MSc Data Science and Management, LUISS Guido Carli
