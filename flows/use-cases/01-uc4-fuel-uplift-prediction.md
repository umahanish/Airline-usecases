# 01 · UC4 Fuel uplift prediction

[Flows index](../README.md) · [Operations page](../../docs/01-airline-operations.md#uc4-fuel-uplift-how-much-fuel-to-load-prediction) · [Interactive explorer](../index.html#01-uc4)

> Predict a safe upper range for burn and holding so planners load less just-in-case fuel, as a recommendation the captain can always overrule.

![End-to-end swimlane for Fuel uplift prediction](../svg/01-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Flight plan build for every flight, then a re-check when the final load sheet weight arrives. |
| Who owns the decision | Captain (dispatcher recommends) |
| Who else acts | Flight dispatcher: shows the recommended extra fuel<br>Captain: decides the final fuel, final authority<br>Load controller: sends final zero fuel weight<br>Fuel efficiency manager: tracks savings and safety margin |
| Systems touched | Flight planning system, Load control system, Fuelling order system, Flight data monitoring |
| Technique | Quantile regression on actual burn and holding history, so planners see a safe upper range, not one number. |
| Maturity, wave, risk | Proven, Wave 1, Tier 1: flight safety, human always decides |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Plan fuel**<br>T-6h to T-120m | Burn above plan plus holding, P50 and P95 | Planned trip fuel and route<br>Holding at destination by hour, history<br>Forecast weather at destination<br>Estimated payload from bookings<br>Tail burn bias | Final zero fuel weight<br>Actual take-off time<br>Actual holding on arrival |
| 2 | **Final weight**<br>T-60m to T-45m | Burn above plan plus holding, final weight | Final zero fuel weight<br>Latest destination weather<br>Slot and expected take-off time<br>Everything from stage 1 | Actual holding on arrival<br>En route re-routes |
| 3 | **Captain decision**<br>T-45m to T-15m | *No model: rule, review or person* | Minimum required fuel<br>Recommended extra fuel<br>Captain's reasons | Actual burn |
| 4 | **Post flight**<br>T+24h to T+30d | *No model: rule, review or person* | Share of flights above P95<br>Landing fuel vs final reserve | · |

## Stage by stage

### 1. Plan fuel (T-6h to T-120m)

- **Who and what:** Flight dispatcher: predict burn and holding range.
- **Systems:** Flight planning system, Weather service.
- **Data in:** Flight plan trip fuel; Destination weather forecast; Holding history by hour; Estimated payload.
- **Model:** predicts *Burn above plan plus holding, P50 and P95* with quantile regression (gradient-boosted). Output: Extra fuel needed at P95, for example 600 kg.
- **Decision gate:** Planned extra above P95 need? ✓ Recommend lower extra fuel · ✗ Keep planned extra fuel
- **Writes back:** Flight planning system: recommended extra fuel.

### 2. Final weight (T-60m to T-45m)

- **Who and what:** Flight dispatcher: re-score with final zero fuel weight.
- **Systems:** Load control system, Flight planning system.
- **Data in:** Final zero fuel weight; Latest destination weather; ATC flow restrictions.
- **Model:** predicts *Burn above plan plus holding, final weight* with same quantile model, final inputs. Output: Updated P95 extra fuel.
- **Decision gate:** Fuel order matches final need? ✓ Confirm fuel order · ✗ Update order to the fueller
- **Writes back:** Fuelling order system: fuel quantity; Flight planning system: revised fuel figures.

### 3. Captain decision (T-45m to T-15m)

- **Who and what:** Captain: captain accepts or adds fuel.
- **Systems:** Flight planning system, Load control system.
- **Data in:** Recommended fuel and P95 range; Captain's own assessment.
- **Model:** none at this step.
- **Decision gate:** Captain accepts the figure? ✓ Load recommended fuel · ✗ Load captain's figure, logged
- **Writes back:** Load control system: final fuel figure; Fuel log: captain discretion reason.

### 4. Post flight (T+24h to T+30d)

- **Who and what:** Fuel efficiency manager: check P95 coverage and fuel saved.
- **Systems:** Flight data monitoring, Data lakehouse, Model registry.
- **Data in:** Actual burn and holding; Fuel on board at landing.
- **Model:** none at this step.
- **Decision gate:** P95 coverage inside band? ✓ Keep model version · ✗ Widen range, retrain
- **Writes back:** Model registry: coverage by route and season.

## Human in the loop and fallback

- **Human in the loop:** Recommendation only. The captain decides the fuel, can always add more, and minimum fuel rules are never touched by the model.
- **Fallback:** Company standard extra fuel by route and season, set by the fuel policy.

## KPIs that move

- **Discretionary fuel carried:** -200 kg per flight (illustrative)
- **Fuel cost saved:** 1 to 2% of fuel to carry fuel (illustrative)
- **Flights landing near final reserve:** No rise vs baseline (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Range too high: extra fuel carried and burned for nothing, money and CO2 wasted.
- **False negative:** Range too low: unplanned holding uses reserve, risk of a diversion and a safety report.
- **Threshold rule:** Recommend at P95 or higher, never below minimum fuel; the model never replaces the required fuel calculation.

## Guard rails

- Captain discretion always wins
- Minimum and reserve fuel rules are fixed
- Recommendation only, logged with reasons

## Connected flows

- [Operations UC3: Flight route and fuel optimisation](01-uc3-flight-route-and-fuel-optimisation.md)
- [Ground UC5: Load control and weight-and-balance assistant](02-uc5-load-control-and-weight-and-balance-assistant.md)
- [Finance UC3: Fuel price and cost forecasting for hedging](07-uc3-fuel-price-and-cost-forecasting-for-hedging.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
