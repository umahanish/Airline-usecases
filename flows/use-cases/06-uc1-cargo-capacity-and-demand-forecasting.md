# 06 · UC1 Cargo capacity and demand forecasting

[Flows index](../README.md) · [Cargo page](../../docs/06-cargo.md#uc1-cargo-capacity-and-demand-forecasting) · [Interactive explorer](../index.html#06-uc1)

> Forecast the belly payload left after passengers, bags and fuel, and how much booked cargo will really turn up, so sales can overbook safely and offloads fall.

![End-to-end swimlane for Cargo capacity and demand forecasting](../svg/06-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Nightly batch for every flight in the 30-day sales window; re-scored at T-24h, at final capacity (T-6h) and at the final load sheet. |
| Who owns the decision | Cargo capacity controller for the flight |
| Who else acts | Cargo revenue analyst: sets the capacity to sell and overbooking<br>Capacity controller: confirms and offloads shipments on the day<br>Load controller: owns the final payload on the load sheet<br>Forwarder: tenders booked shipments at the warehouse |
| Systems touched | Cargo management system, PSS reservations, Flight planning system, Load control system |
| Technique | Two models: free payload per flight (after passengers, bags and fuel) and booked cargo show-up by lane and commodity, each re-scored per horizon. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Sales window**<br>T-30d to T-7d | Free belly payload at departure (kg and m3) | Aircraft type and planned registration<br>Forecast passengers per cabin<br>Average bag weight by route and season<br>Typical planned fuel for the sector<br>Cargo booked vs last year by lane | Check-in count and bags<br>Fuel on the day's flight plan<br>Which bookings tender |
| 2 | **Booking close-in**<br>T-7d to T-24h | Booked kg actually tendered, per flight | Forwarder's past show rate<br>Commodity and product (general, express)<br>Booked weight vs volume<br>Days since booking<br>Allotment or spot booking | Actual tendered weight<br>Pieces measured at acceptance<br>Free payload on the day |
| 3 | **Final capacity**<br>T-6h to T-2h | Free payload at the final load sheet | Checked-in passengers<br>Bags checked so far<br>Planned take-off fuel<br>Accepted cargo weight and volume<br>Mail weight | Late bags<br>Final fuel uplift<br>Last-minute pax changes |
| 4 | **Final load sheet**<br>T-90m to T-30m | *No model: rule, review or person* | Actual zero fuel weight estimate<br>Final fuel<br>Built ULD weights | · |
| 5 | **After departure**<br>T+1d to T+30d | *No model: rule, review or person* | Actual free payload<br>Actual tendered kg<br>Offloads and their cost | · |

## Stage by stage

### 1. Sales window (T-30d to T-7d)

- **Who and what:** Cargo revenue analyst: set capacity to sell per flight.
- **Systems:** Cargo management system, PSS reservations.
- **Data in:** Passenger forecast from 05-uc1; Planned aircraft and fuel by route; Cargo bookings by lane; Seasonal lane history.
- **Model:** predicts *Free belly payload at departure (kg and m3)* with regression on pax, bag and fuel forecasts. Output: P20 free payload, for example 9.2 t and 38 m3.
- **Decision gate:** Booked inside P20 capacity? ✓ Keep selling the lane · ✗ Close lane, waitlist
- **Writes back:** Cargo management system: capacity to sell per flight.

### 2. Booking close-in (T-7d to T-24h)

- **Who and what:** Cargo revenue analyst: forecast which bookings will really tender.
- **Systems:** Cargo management system.
- **Data in:** Bookings with weight and volume; Forwarder show-up history; Allotment use.
- **Model:** predicts *Booked kg actually tendered, per flight* with show-up classifier per booking, rolled up. Output: Expected tendered kg with P90.
- **Decision gate:** P90 tendered fits capacity? ✓ Accept more bookings · ✗ Stop overbooking, waitlist
- **Writes back:** Cargo management system: overbooking level per flight.

### 3. Final capacity (T-6h to T-2h)

- **Who and what:** Capacity controller: confirm shipments against the day's payload.
- **Systems:** Cargo management system, Flight planning system, DCS.
- **Data in:** Check-in passengers and bags; Fuel on the flight plan; Shipments accepted at the warehouse.
- **Model:** predicts *Free payload at the final load sheet* with short-horizon regression with P10 cut. Output: Payload gap, for example 1.4 t short.
- **Decision gate:** Accepted cargo fits payload? ✓ Confirm all for loading · ✗ Plan offload by priority
- **Writes back:** Cargo management system: confirmed and offload list; Load control: planned cargo weight.

### 4. Final load sheet (T-90m to T-30m)

- **Who and what:** Load controller: offload decision on the final figures.
- **Systems:** Load control system, Cargo management system.
- **Data in:** Final bag count and weight; Final fuel figure; Final passenger count.
- **Model:** none at this step.
- **Decision gate:** Cargo within final limit? ✓ Load as planned · ✗ Offload lowest priority first
- **Writes back:** Cargo management system: offloaded shipments rebooked.

### 5. After departure (T+1d to T+30d)

- **Who and what:** Cargo data scientist: compare forecast and flown payload.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Flown cargo per flight; Offload log; Unused payload.
- **Model:** none at this step.
- **Decision gate:** Error inside agreed band? ✓ Keep model versions · ✗ Drift alert, retrain
- **Writes back:** Model registry: error by route and horizon.

## Human in the loop and fallback

- **Human in the loop:** Analyst approves overbooking on each flight; the load controller alone decides the final payload, the model only ranks offloads.
- **Fallback:** Fixed capacity per aircraft type minus a standard passenger and bag allowance, with no overbooking.

## KPIs that move

- **Cargo load factor:** 68% belly (illustrative)
- **Offloads:** Under 1.5% of booked kg (illustrative)
- **Unused payload at departure:** Down 20% (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Over-forecast space: cargo sold that cannot fly, offloads, missed deliveries and an angry forwarder.
- **False negative:** Under-forecast space: belly flies empty, revenue lost that cannot be sold later.
- **Threshold rule:** Sell to the P20 free payload; offload priority (express, pharma, live animals first to fly) is a published rule.

## Guard rails

- Load control limits are hard; the model never sets payload
- Offload priority follows the published rules

## Connected flows

- [Commercial UC3: No-show and overbooking model](05-uc3-no-show-and-overbooking-model.md)
- [Commercial UC1: Demand forecasting for revenue management](05-uc1-demand-forecasting-for-revenue-management.md)
- [Operations UC4: Fuel uplift prediction](01-uc4-fuel-uplift-prediction.md)
- [Ground UC5: Load control and weight-and-balance assistant](02-uc5-load-control-and-weight-and-balance-assistant.md)
- [Cargo UC2: Cargo dynamic pricing and spot quotes](06-uc2-cargo-dynamic-pricing-and-spot-quotes.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
