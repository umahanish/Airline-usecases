# 04 · UC1 Meal quantity forecasting

[Flows index](../README.md) · [Catering page](../../docs/04-catering.md#uc1-meal-quantity-forecasting) · [Interactive explorer](../index.html#04-uc1)

> Forecast how many passengers will board each cabin, re-scored as departure nears, so the kitchen loads enough meals without binning trays for no-shows.

![End-to-end swimlane for Meal quantity forecasting](../svg/04-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A flight enters the 17-day catering window; re-scored at T-72h, at check-in open, at final load (T-6h) and in the top-up window. |
| Who owns the decision | Catering planner for the flight |
| Who else acts | Catering planner: sets meal counts per cabin at each cut-off<br>Kitchen production lead: cooks and packs to the released counts<br>Revenue analyst: owns the no-show model the counts reuse<br>Cabin crew: report shortages and spare meals after service |
| Systems touched | Catering management system, PSS reservations, DCS (departure control), Kitchen production system |
| Technique | Show-up forecast by cabin that reuses the commercial no-show model (05-uc3), with a separate target at each cut-off and an asymmetric loss that punishes shortages. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Minutes from scheduled departure |
| Runs in this repo | [No-show batch job](../../infrastructure/labs/lab-2-train-gate-register.md) in the [infrastructure](../../infrastructure/README.md) platform |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Early estimate**<br>T-17d to T-72h | Passengers who will board, per cabin | Bookings on hand per cabin<br>Days to departure<br>Route and season no-show rate<br>Group and corporate share<br>Show-up forecast from 05-uc3 | Check-in status<br>Aircraft swap on the day<br>Inbound delays and misconnects<br>Final boarded count |
| 2 | **Check-in opens**<br>T-24h to T-6h | Checked-in plus late check-in shows, per cabin | Checked in per cabin<br>Bookings still open<br>Bags declared<br>Inbound connection buffer (scheduled)<br>Everything from stage 1 | Security and lounge scans<br>Inbound actual arrival<br>Final boarded count |
| 3 | **Final load count**<br>T-6h to T-3h | Passengers boarded per cabin at door close | Checked in per cabin<br>Upgrades and downgrades cleared<br>Standby list size<br>Special meals confirmed<br>Bags dropped | Gate no-shows<br>Late misconnects<br>Door-close count |
| 4 | **Top-up window**<br>T-3h to T-45m | Shortfall: boarded minus meals loaded, per cabin | Checked in vs meals loaded<br>Through security or not<br>Inbound arrivals with transfer pax<br>Operational upgrades at the gate | Final boarded count<br>Last-minute offloads |
| 5 | **After the flight**<br>T+7h to T+48h | *No model: rule, review or person* | Actual boarded per cabin<br>Meals left over per cabin<br>Shortages reported by crew | · |

## Stage by stage

### 1. Early estimate (T-17d to T-72h)

- **Who and what:** Catering planner: meal count estimate for kitchen planning.
- **Systems:** Catering management system, PSS reservations.
- **Data in:** Bookings by cabin; No-show history by route; Special meal requests; Aircraft type and cabin layout.
- **Model:** predicts *Passengers who will board, per cabin* with no-show model (05-uc3) rolled up by cabin. Output: Mean and P80 boarded per cabin, for example 268 and 279.
- **Decision gate:** Estimate within standing order? ✓ Keep standing meal order · ✗ Send revised count to kitchen
- **Writes back:** Catering system: estimated meal count per cabin.

### 2. Check-in opens (T-24h to T-6h)

- **Who and what:** Catering planner: re-score once online check-in opens.
- **Systems:** DCS, Catering management system.
- **Data in:** Online check-in events; Bags declared; Late bookings and cancellations; Special meal changes.
- **Model:** predicts *Checked-in plus late check-in shows, per cabin* with gradient-boosted model on check-in features. Output: P80 boarded per cabin vs meals in production.
- **Decision gate:** Production covers P80 shows? ✓ Keep production plan · ✗ Add meals to production run
- **Writes back:** Kitchen production system: meal quantities per flight.

### 3. Final load count (T-6h to T-3h)

- **Who and what:** Catering planner: fix the meal count that goes on the trolleys.
- **Systems:** Catering management system, DCS.
- **Data in:** Check-in count per cabin; Special meals confirmed; Upgrades cleared; Crew meal count.
- **Model:** predicts *Passengers boarded per cabin at door close* with short-horizon regression with P80 cut. Output: Load count per cabin, for example 274 economy.
- **Decision gate:** Load count at P80 boarded? ✓ Release final load to kitchen · ✗ Planner adjusts count
- **Writes back:** Catering system: final meal load per cabin; Load control: catering weight estimate.

### 4. Top-up window (T-3h to T-45m)

- **Who and what:** Catering dispatcher: check whether loaded meals cover boarding.
- **Systems:** DCS, Catering management system.
- **Data in:** Late check-ins; Security scans; Inbound actual arrivals; Gate upgrades.
- **Model:** predicts *Shortfall: boarded minus meals loaded, per cabin* with short-horizon classifier on scan events. Output: Probability of a shortfall above 3 meals.
- **Decision gate:** Loaded meals cover boarding? ✓ No top-up needed · ✗ Send top-up van to aircraft
- **Writes back:** Catering system: top-up order.

### 5. After the flight (T+7h to T+48h)

- **Who and what:** Catering data scientist: compare meals loaded, eaten and missing.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Leftover counts from 04-uc5; Crew shortage reports; Final boarded list.
- **Model:** none at this step.
- **Decision gate:** Waste and shortage in band? ✓ Keep model version · ✗ Drift alert, retrain
- **Writes back:** Model registry: waste and shortage by route.

## Human in the loop and fallback

- **Human in the loop:** The planner releases every count and can override for known events; special meals are loaded as booked by rule and the model never cuts them.
- **Fallback:** Load booked passengers minus the route's historical no-show rate, capped so no cabin goes below its check-in count.

## KPIs that move

- **Food waste per flight:** Down 30% vs catering every booking (illustrative)
- **Shortage reports:** Under 1 per 100 flights (illustrative)
- **Catering cost per passenger:** Down 4% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Over-forecast: meals loaded for people who never board, food binned and extra weight carried.
- **False negative:** Under-forecast: passengers with no meal or no choice, complaints and a costly top-up van.
- **Threshold rule:** Load to P80 boarded, not the mean, and report waste and shortage as two numbers, never one accuracy score.

## Guard rails

- Special meals (allergy, religious) are rule-based, never cut
- No nationality or religion as a per-person feature
- Planner overrides logged with reason

## Connected flows

- [Commercial UC3: No-show and overbooking model](05-uc3-no-show-and-overbooking-model.md)
- [Catering UC2: Meal choice prediction](04-uc2-meal-choice-prediction.md)
- [Catering UC4: Kitchen production and procurement planning](04-uc4-kitchen-production-and-procurement-planning.md)
- [Catering UC5: Waste measurement with computer vision](04-uc5-waste-measurement-with-computer-vision.md)
- [Cargo UC1: Cargo capacity and demand forecasting](06-uc1-cargo-capacity-and-demand-forecasting.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
