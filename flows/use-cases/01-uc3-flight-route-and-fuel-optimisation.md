# 01 · UC3 Flight route and fuel optimisation

[Flows index](../README.md) · [Operations page](../../docs/01-airline-operations.md#uc3-flight-route-and-fuel-optimisation) · [Interactive explorer](../index.html#01-uc3)

> Pick the route, cruise level and speed that burn the least fuel for the time needed, using ML forecasts of congestion, with the dispatcher and captain deciding.

![End-to-end swimlane for Flight route and fuel optimisation](../svg/01-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Flight plan build for every flight, plus an in-flight check when winds or airspace change. |
| Who owns the decision | Flight dispatcher (captain has final authority) |
| Who else acts | Flight dispatcher: builds and releases the flight plan<br>Captain: accepts or changes the plan, final authority<br>Air traffic control: approves routes and levels<br>Fuel efficiency manager: tracks savings and bias |
| Systems touched | Flight planning system, Weather service, ATC flow restriction feed, ACARS |
| Technique | Route optimisation over wind and weather grids and airspace rules, with ML forecasts of congestion and route delay. |
| Maturity, wave, risk | Proven, Wave 1, Tier 1: flight safety, human always decides |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Route outlook**<br>T-24h to T-6h | Delay or re-route risk per airway segment | Forecast winds aloft<br>Planned airspace closures<br>Traffic history by airway and hour<br>Day of week and season | Flow restrictions issued on the day<br>Actual take-off time<br>Final payload |
| 2 | **Flight plan build**<br>T-6h to T-120m | Trip fuel and flight time per candidate route | Latest winds and temperatures<br>Estimated take-off weight<br>Tail performance degradation<br>Route congestion forecast | Final zero fuel weight<br>ATC clearance changes<br>Holding at destination |
| 3 | **Dispatch briefing**<br>T-120m to T-60m | *No model: rule, review or person* | Filed route and fuel<br>NOTAMs on route<br>Alternates chosen | Actual winds en route |
| 4 | **In flight**<br>Off-block to arrival | Fuel and time saved by a route change now | Fuel on board now<br>Updated winds ahead<br>Airspace opened or closed<br>Time to destination | Holding at destination<br>Actual landing time |
| 5 | **Post flight**<br>T+24h to T+30d | *No model: rule, review or person* | Burn bias by tail and route<br>Congestion forecast error | · |

## Stage by stage

### 1. Route outlook (T-24h to T-6h)

- **Who and what:** Flight dispatcher: forecast congestion on candidate routes.
- **Systems:** Flight planning system, ATC flow restriction feed.
- **Data in:** Wind and weather forecast grids; Airspace closures and restrictions; Historical traffic by airway and hour.
- **Model:** predicts *Delay or re-route risk per airway segment* with congestion forecast (gradient-boosted). Output: Expected extra minutes per candidate route.
- **Decision gate:** Preferred route likely open? ✓ Plan on preferred route · ✗ Plan with alternates
- **Writes back:** Flight planning system: route candidates.

### 2. Flight plan build (T-6h to T-120m)

- **Who and what:** Flight planning system (automatic): optimise route, level and speed.
- **Systems:** Flight planning system, Weather service.
- **Data in:** Latest wind grids; Estimated payload; Aircraft performance factor by tail.
- **Model:** predicts *Trip fuel and flight time per candidate route* with performance model plus route optimiser. Output: Fuel and time per route, cheapest legal first.
- **Decision gate:** Route ATC compliant? ✓ File the flight plan · ✗ Re-route and re-check
- **Writes back:** Flight planning system: filed flight plan; ATC: flight plan message.

### 3. Dispatch briefing (T-120m to T-60m)

- **Who and what:** Captain: captain reviews and accepts the plan.
- **Systems:** Flight planning system.
- **Data in:** Briefing package; NOTAMs and weather.
- **Model:** none at this step.
- **Decision gate:** Captain accepts the plan? ✓ Release the flight · ✗ Re-plan with captain input
- **Writes back:** Flight planning system: released plan and sign-off.

### 4. In flight (Off-block to arrival)

- **Who and what:** Flight dispatcher: check for a better route as winds update.
- **Systems:** ACARS, Flight planning system, Weather service.
- **Data in:** ACARS position and fuel on board; Updated wind grids; Airspace changes.
- **Model:** predicts *Fuel and time saved by a route change now* with re-optimisation on updated winds. Output: Saving in kg and minutes per option.
- **Decision gate:** Saving worth it and ATC can? ✓ Send re-route advice to crew · ✗ Keep the filed route
- **Writes back:** ACARS: re-route advisory to the flight deck.

### 5. Post flight (T+24h to T+30d)

- **Who and what:** Fuel efficiency manager: planned vs actual burn and time.
- **Systems:** Data lakehouse, Flight planning system.
- **Data in:** Actual burn from flight data; Actual route flown.
- **Model:** none at this step.
- **Decision gate:** Burn bias inside band? ✓ Keep performance factors · ✗ Update tail factor, retrain
- **Writes back:** Flight planning system: tail performance factor.

## Human in the loop and fallback

- **Human in the loop:** Dispatcher releases every plan and the captain can change it. In flight, a re-route is advice to the crew and needs ATC clearance.
- **Fallback:** Standard company routes and the flight planning system's own optimiser without the ML congestion forecast.

## KPIs that move

- **Fuel per block hour:** -1 to 2% on long flights (illustrative)
- **CO2 per flight:** -1.5 tonnes on a 7 hour flight (illustrative)
- **Re-route advice taken:** 35% of advisories (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Route picked as faster that is congested: holding or re-route burns the saving and adds delay.
- **False negative:** Better route missed: fuel and time lost on that flight, a small cost repeated every day.
- **Threshold rule:** Only advise a change when the saving beats the forecast error band; the model never replaces dispatcher or captain checks.

## Guard rails

- Outputs must be ATC compliant
- Captain has final authority
- EASA Level 1 style assistance, human decides
- Minimum fuel rules unchanged

## Connected flows

- [Operations UC4: Fuel uplift prediction](01-uc4-fuel-uplift-prediction.md)
- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
