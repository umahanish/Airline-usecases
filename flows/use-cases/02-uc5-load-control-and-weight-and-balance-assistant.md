# 02 · UC5 Load control and weight-and-balance assistant

[Flows index](../README.md) · [Ground page](../../docs/02-ground-services.md#uc5-load-control-and-weight-and-balance-assistant) · [Interactive explorer](../index.html#02-uc5)

> Predict final bag and cargo weight early so load planners avoid last-minute load sheet changes; the certified load calculation always decides.

![End-to-end swimlane for Load control and weight-and-balance assistant](../svg/02-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Load plan opened for a flight, then re-scored as check-in and cargo acceptance progress. |
| Who owns the decision | Load controller (certified) |
| Who else acts | Load controller: builds and issues the certified load sheet<br>Cargo load planner: plans belly cargo and offloads<br>Captain: accepts the load sheet<br>Flight dispatcher: uses weight for the fuel estimate |
| Systems touched | Load control system, DCS, Cargo management system, ACARS |
| Technique | Regression of final baggage and cargo weight per hold, shown as advice inside the certified load control process. |
| Maturity, wave, risk | Experimental, Wave 3, Tier 1: flight safety, human always decides |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Early load plan**<br>T-24h to T-6h | Final bag and cargo weight per hold | Booked passengers by cabin<br>Bags per passenger by route and season<br>Booked cargo weight<br>Show-up forecast | Bags actually checked<br>Cargo actually accepted<br>Final passenger count |
| 2 | **Check-in progress**<br>T-6h to T-60m | Final bag and cargo weight given progress | Bags checked and weighed so far<br>Passengers still to check in<br>Cargo accepted vs booked<br>Transfer bags inbound | Late check-ins<br>Final offloads |
| 3 | **Final load sheet**<br>T-45m to T-15m | *No model: rule, review or person* | Actual weights loaded<br>Passengers boarded<br>Final fuel | Last-minute changes |
| 4 | **Last-minute changes**<br>T-15m to off-block | *No model: rule, review or person* | Change in weight and position | Actual burn |
| 5 | **After departure**<br>T+24h to T+30d | *No model: rule, review or person* | Weight error per hold<br>Load sheet changes avoided | · |

## Stage by stage

### 1. Early load plan (T-24h to T-6h)

- **Who and what:** Load controller: predict final bag and cargo weight.
- **Systems:** Load control system, Cargo management system, PSS reservations.
- **Data in:** Booked passengers by cabin; Booked cargo; Historical bag weights by route.
- **Model:** predicts *Final bag and cargo weight per hold* with quantile regression. Output: Weight per hold, P50 and P90.
- **Decision gate:** P90 load inside limits? ✓ Plan load as normal · ✗ Warn cargo, plan offload early
- **Writes back:** Load control system: advisory weight estimate; Cargo management system: space warning.

### 2. Check-in progress (T-6h to T-60m)

- **Who and what:** Load controller: re-score as bags and cargo arrive.
- **Systems:** DCS, Load control system, Cargo management system.
- **Data in:** Bags checked so far; Cargo accepted; Transfer bags expected.
- **Model:** predicts *Final bag and cargo weight given progress* with same model, live features. Output: Updated weight per hold with P90.
- **Decision gate:** Change from early plan small? ✓ Keep the load plan · ✗ Re-plan holds and fuel estimate
- **Writes back:** Load control system: updated advisory estimate; Flight planning system: estimated weight.

### 3. Final load sheet (T-45m to T-15m)

- **Who and what:** Load controller: certified calculation issues the sheet.
- **Systems:** Load control system, ACARS.
- **Data in:** Actual bag and cargo weights; Final passenger count; Fuel figure.
- **Model:** none at this step.
- **Decision gate:** Certified sheet inside limits? ✓ Issue load sheet to captain · ✗ Re-plan load, recalculate
- **Writes back:** Load control system: certified load sheet; ACARS: load sheet to flight deck.

### 4. Last-minute changes (T-15m to off-block)

- **Who and what:** Load controller: apply last-minute changes if any.
- **Systems:** Load control system, ACARS.
- **Data in:** Offloaded passengers and bags; Late cargo changes.
- **Model:** none at this step.
- **Decision gate:** Change inside LMC tolerance? ✓ Send LMC to flight deck · ✗ Issue a new load sheet
- **Writes back:** ACARS: last-minute change message.

### 5. After departure (T+24h to T+30d)

- **Who and what:** Load control analyst: compare predicted and actual weights.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Final load sheets; Last-minute changes log.
- **Model:** none at this step.
- **Decision gate:** P90 coverage inside band? ✓ Keep model version · ✗ Retrain, review by route
- **Writes back:** Model registry: error by route and season.

## Human in the loop and fallback

- **Human in the loop:** Advice only. The certified load calculation and the load controller decide; the captain accepts the sheet.
- **Fallback:** Standard bag weights and the certified load control process as today.

## KPIs that move

- **Load sheet re-issues:** -30% (illustrative)
- **Departures delayed by load control:** -20% (illustrative)
- **Cargo offloaded late:** -25% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Over-predict: cargo offloaded early that would have fitted, revenue lost.
- **False negative:** Under-predict: late re-plan, load sheet re-issued, delay, and fuel figure changed at the last minute.
- **Threshold rule:** Plan on P90 weight; the model never replaces the certified load calculation or any required check.

## Guard rails

- Certified load calculation decides
- ML only suggests, advisory label in the system
- Safety critical: Tier 1 oversight

## Connected flows

- [Operations UC4: Fuel uplift prediction](01-uc4-fuel-uplift-prediction.md)
- [Commercial UC3: No-show and overbooking model](05-uc3-no-show-and-overbooking-model.md)
- [Cargo UC1: Cargo capacity and demand forecasting](06-uc1-cargo-capacity-and-demand-forecasting.md)
- [Cargo UC5: ULD build-up optimisation](06-uc5-uld-build-up-optimisation.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
