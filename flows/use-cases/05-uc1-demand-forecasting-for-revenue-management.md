# 05 · UC1 Demand forecasting for revenue management

[Flows index](../README.md) · [Commercial page](../../docs/05-commercial.md#uc1-demand-forecasting-for-revenue-management) · [Interactive explorer](../index.html#05-uc1)

> Forecast demand by fare level for every future flight so the RM system protects seats for late, high-fare bookers.

![End-to-end swimlane for Demand forecasting for revenue management](../svg/05-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Nightly RM batch for all flights in the booking window, plus re-forecast on a demand shock (event, competitor schedule change). |
| Who owns the decision | Revenue analyst for the market |
| Who else acts | Revenue analyst: reviews forecasts, sets overrides for known events<br>Pricing manager: owns fare structure the forecast is mapped to<br>Network planner: reads unconstrained demand for frequency decisions |
| Systems touched | PSS inventory, RM system, Competitor fare feed |
| Technique | Probabilistic time-series forecast by origin-destination, point of sale and fare level, with unconstraining of turned-away demand. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Booking opens**<br>T-330d to T-90d | Final demand per fare level (unconstrained) | Same flight last year<br>Day of week and season<br>Capacity and aircraft type<br>Known events at origin and destination | This year's booking pace<br>Competitor fare moves<br>Final aircraft swap |
| 2 | **Booking window**<br>T-90d to T-7d | Remaining demand to come per fare level | Bookings on hand vs last year<br>Pickup over last 7 and 30 days<br>Competitor lowest fare<br>Look-to-book ratio<br>Days to departure | Late corporate demand<br>Final no-show rate<br>Day-of disruption |
| 3 | **Close-in**<br>T-7d to T-1d | Close-in demand and spill per fare level | Bookings on hand<br>Group seats released<br>Connecting demand from inbound flights<br>Recent spill (closed classes) | Who will show up<br>Gate misconnects |
| 4 | **Post departure**<br>T+1d to T+30d | *No model: rule, review or person* | Actual demand per fare level<br>Forecast error by market | · |

## Stage by stage

### 1. Booking opens (T-330d to T-90d)

- **Who and what:** Revenue analyst: baseline forecast from seasonal history.
- **Systems:** RM system, Data lakehouse.
- **Data in:** Historical bookings by O&D; Schedule and capacity; Event and holiday calendar.
- **Model:** predicts *Final demand per fare level (unconstrained)* with seasonal probabilistic forecast. Output: Mean and P10-P90 demand per fare level.
- **Decision gate:** Forecast inside normal band? ✓ Publish to RM optimiser · ✗ Analyst reviews and overrides
- **Writes back:** RM system: demand forecast per fare level.

### 2. Booking window (T-90d to T-7d)

- **Who and what:** Revenue analyst: nightly re-forecast with booking pace.
- **Systems:** PSS inventory, RM system, Competitor fare feed.
- **Data in:** Bookings and cancellations to date; Competitor fares and schedules; Shopping requests (looks).
- **Model:** predicts *Remaining demand to come per fare level* with pickup model plus probabilistic correction. Output: Remaining demand distribution per fare level.
- **Decision gate:** Pickup tracking the forecast? ✓ Keep bid prices · ✗ Re-optimise, raise protection
- **Writes back:** RM system: bid prices per leg; PSS inventory: booking limits per class.

### 3. Close-in (T-7d to T-1d)

- **Who and what:** Revenue analyst: close-in demand check and spill estimate.
- **Systems:** RM system, PSS inventory.
- **Data in:** Close-in bookings; Group and corporate releases; Inbound connection loads.
- **Model:** predicts *Close-in demand and spill per fare level* with short-horizon forecast. Output: Expected spill and late high-fare demand.
- **Decision gate:** Late high-fare demand left? ✓ Hold seats for it · ✗ Release seats to lower classes
- **Writes back:** PSS inventory: class availability.

### 4. Post departure (T+1d to T+30d)

- **Who and what:** RM data scientist: forecast accuracy review and retrain.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Final flown and spill counts; Forecast vs actual.
- **Model:** none at this step.
- **Decision gate:** Error inside agreed band? ✓ Keep model version · ✗ Drift alert, retrain
- **Writes back:** Model registry: accuracy metrics per market.

## Human in the loop and fallback

- **Human in the loop:** Analysts override for events the model cannot know (a new route launch, a concert) and every override is logged.
- **Fallback:** RM system runs on its own vendor forecast or last approved forecast; bid prices freeze at yesterday's values.

## KPIs that move

- **RASK:** +1 to 2% on forecast markets (illustrative)
- **Load factor:** 82% (illustrative)
- **Forecast error (WMAPE):** 18% at T-30d (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Over-forecast: seats protected for demand that never comes, flight departs with empty high-fare seats.
- **False negative:** Under-forecast: cheap seats sold early, late business travellers spill to a competitor.
- **Threshold rule:** On peak flights bias protection upward; spilled high-fare demand costs more than one empty seat.

## Guard rails

- No coordination signals with competitors (competition law)
- Overrides logged with reason

## Connected flows

- [Commercial UC2: Continuous and dynamic pricing](05-uc2-continuous-and-dynamic-pricing.md)
- [Commercial UC3: No-show and overbooking model](05-uc3-no-show-and-overbooking-model.md)
- [Commercial UC5: Network and schedule planning simulation](05-uc5-network-and-schedule-planning-simulation.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
