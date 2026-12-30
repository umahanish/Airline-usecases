# 05 · UC5 Network and schedule planning simulation

[Flows index](../README.md) · [Commercial page](../../docs/05-commercial.md#uc5-network-and-schedule-planning-simulation) · [Interactive explorer](../index.html#05-uc5)

> Simulate routes, frequencies and timings before a season to pick the schedule with the best profit inside fleet, slot and traffic-right limits.

![End-to-end swimlane for Network and schedule planning simulation](../svg/05-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Season planning cycle (twice a year) or a new route proposal. |
| Who owns the decision | Head of network planning |
| Who else acts | Network planner: builds scenarios<br>Fleet planner: confirms aircraft availability<br>Commercial director: approves the schedule<br>Slot coordinator: confirms airport slots |
| Systems touched | Network planning suite, Fleet plan, Slot coordination portal |
| Technique | Market-size and passenger-choice (QSI or logit) models, then schedule optimisation and scenario simulation. |
| Maturity, wave, risk | Proven, Wave 2, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Scenario build**<br>T-18m to T-12m | Passenger share and route profit per scenario | O&D market size<br>Competitor frequency and timing<br>Connecting bank structure at the hub<br>Aircraft available by type | Slots granted<br>Competitor reaction<br>Fuel price |
| 2 | **Slots and approval**<br>T-12m to T-6m | Route profit with granted slots | Slots granted vs requested<br>Updated route profit | Actual demand<br>Disruption on the new timings |
| 3 | **Season review**<br>Season end | *No model: rule, review or person* | Route profit vs plan<br>Share vs simulated share | · |

## Stage by stage

### 1. Scenario build (T-18m to T-12m)

- **Who and what:** Network planner: build route and frequency scenarios.
- **Systems:** Network planning suite.
- **Data in:** Market demand data (MIDT or similar); Competitor schedules; Fleet plan; Traffic rights.
- **Model:** predicts *Passenger share and route profit per scenario* with passenger-choice model + schedule optimiser. Output: Profit and spill per scenario.
- **Decision gate:** Scenario beats current plan? ✓ Request slots · ✗ Drop or rework scenario
- **Writes back:** Planning suite: candidate schedule.

### 2. Slots and approval (T-12m to T-6m)

- **Who and what:** Commercial director: approve schedule once slots are known.
- **Systems:** Slot coordination portal, Network planning suite.
- **Data in:** Slot allocations; Updated fuel and cost assumptions.
- **Model:** predicts *Route profit with granted slots* with re-run simulation. Output: Profit range per route.
- **Decision gate:** Profit within risk appetite? ✓ Publish schedule · ✗ Adjust timing or frequency
- **Writes back:** PSS: published schedule; RM system: new flights to forecast.

### 3. Season review (Season end)

- **Who and what:** Network planner: compare simulated and actual route results.
- **Systems:** Data lakehouse.
- **Data in:** Actual route revenue and cost.
- **Model:** none at this step.
- **Decision gate:** Choice model still calibrated? ✓ Keep model · ✗ Recalibrate choice model
- **Writes back:** Planning suite: calibration.

## Human in the loop and fallback

- **Human in the loop:** Every schedule is approved by the commercial director; the simulation only ranks scenarios.
- **Fallback:** Roll the current season forward with manual adjustments.

## KPIs that move

- **Route profit:** Top-quartile routes +4% (illustrative)
- **Aircraft utilisation:** 13.5 block hours a day (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Launch a route the model liked that loses money: a season of losses and an exit cost.
- **False negative:** Skip a route that would have worked: a competitor takes the market.
- **Threshold rule:** New routes need profit above the threshold under the pessimistic demand case.

## Guard rails

- Traffic rights and slot rules are hard constraints
- No coordination with competitors

## Connected flows

- [Commercial UC1: Demand forecasting for revenue management](05-uc1-demand-forecasting-for-revenue-management.md)
- [Crew UC1: Pairing and rostering optimisation](09-uc1-pairing-and-rostering-optimisation.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
