# 05 · UC3 No-show and overbooking model

[Flows index](../README.md) · [Commercial page](../../docs/05-commercial.md#uc3-no-show-and-overbooking-model) · [Interactive explorer](../index.html#05-uc3)

> Three horizons, three targets: flight-level show-ups for overbooking, checked-in no-show for upgrades and standby, and gate misconnect for offloads.

![End-to-end swimlane for No-show and overbooking model](../svg/05-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Nightly RM batch from booking open; re-scored at check-in open and again from T-60m as passengers scan through the airport. |
| Who owns the decision | Revenue analyst (overbooking level); gate supervisor (on the day) |
| Who else acts | Revenue analyst: sets the authorised level (AU) above capacity<br>Check-in and upgrade desk: runs upgrades and the standby list<br>Gate supervisor: decides offloads, volunteers and denied boarding<br>Catering planner: uses the same show-up forecast for meal counts |
| Systems touched | PSS reservations and inventory, DCS (departure control), BRS (baggage reconciliation) |
| Technique | Classification per passenger name record (PNR), rolled up to a flight-level show-up distribution; a separate model per horizon. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Minutes from scheduled departure |
| Runs in this repo | [No-show batch job](../../infrastructure/labs/lab-2-train-gate-register.md) in the [infrastructure](../../infrastructure/README.md) platform |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Booking and RM**<br>T-330d to T-1d | Number of booked passengers who show up (flight level) | Fare class and refundability<br>Days between booking and departure<br>Group or corporate booking<br>Connecting itinerary or point to point<br>Route and season no-show history<br>Frequent flyer tier (not nationality) | Check-in status<br>Bag drop<br>Inbound flight delay<br>Security and lounge scans |
| 2 | **Check-in and bag**<br>T-24h to T-3h | Checked-in passenger fails to board (per PNR) | Checked in or not<br>Seat chosen<br>Bags declared<br>APIS complete<br>Inbound flight status (scheduled)<br>Everything from stage 1 | Security pass<br>Lounge entry<br>Inbound actual arrival |
| 3 | **Gate and standby**<br>T-60m to T-15m | Passenger misses gate close (misconnect or late) | Through security or not<br>Minutes since last scan<br>Connection buffer vs minimum connect time<br>Walk time to gate<br>Bag already loaded | Door closure time<br>Final boarded count |
| 4 | **After departure**<br>T+1d to T+30d | *No model: rule, review or person* | Actual show-ups per flight<br>Denied boarding events and cost | · |

## Stage by stage

### 1. Booking and RM (T-330d to T-1d)

- **Who and what:** Revenue analyst: set overbooking level for the flight.
- **Systems:** PSS inventory, RM system.
- **Data in:** PNRs and ticket status; Historical no-shows by route; Group and corporate bookings.
- **Model:** predicts *Number of booked passengers who show up (flight level)* with PNR classifier rolled up to a distribution. Output: Expected no-shows with P90, for example 16 pax (8.5%).
- **Decision gate:** Booked within authorised level? ✓ Ticket and keep selling · ✗ Close class, waitlist
- **Writes back:** PSS inventory: authorised level (AU) per cabin; Catering: early meal count estimate.

### 2. Check-in and bag (T-24h to T-3h)

- **Who and what:** Upgrade and standby desk: re-score once check-in opens.
- **Systems:** DCS, PSS reservations.
- **Data in:** Online check-in events; Seat selection; Bag declared or dropped; APIS data complete.
- **Model:** predicts *Checked-in passenger fails to board (per PNR)* with gradient-boosted classifier, check-in features. Output: Projected shows vs seats per cabin.
- **Decision gate:** Projected shows above seats? ✓ Clear upgrades and standby · ✗ Start volunteer offers early
- **Writes back:** DCS: upgrade and standby priority list; DCS: volunteer offer flag.

### 3. Gate and standby (T-60m to T-15m)

- **Who and what:** Gate supervisor: predict who will not reach the gate.
- **Systems:** DCS gate, BRS, AODB.
- **Data in:** Security and lounge scans; Inbound flight actual arrival; Gate distance and walk time.
- **Model:** predicts *Passenger misses gate close (misconnect or late)* with short-horizon classifier on scan events. Output: Probability of not boarding, per passenger.
- **Decision gate:** Passenger boarded or reachable? ✓ Board, hold seat · ✗ Offload, pull bag, clear standby
- **Writes back:** DCS: offload and standby seat release; BRS: bag pull instruction.

### 4. After departure (T+1d to T+30d)

- **Who and what:** RM data scientist: compare predicted and actual show-ups.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Final flown list; Denied boarding and offload log.
- **Model:** none at this step.
- **Decision gate:** Calibration inside band? ✓ Keep model version · ✗ Drift alert, retrain
- **Writes back:** Model registry: calibration by route and horizon.

## Human in the loop and fallback

- **Human in the loop:** Analyst approves AU on sensitive flights; gate supervisor alone decides offloads and denied boarding, the model only ranks.
- **Fallback:** Route-level historical no-show rate with a conservative cap on AU; gate staff use the standard boarding cut-off.

## KPIs that move

- **Spoilage (empty seats):** 1.2% of seats (illustrative)
- **Denied boardings:** Under 1 per 10,000 pax (illustrative)
- **Compensation cost:** EU261 and own policy (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Predict a no-show who then shows: overbooked, denied boarding, compensation and a lost customer.
- **False negative:** Predict a show who then no-shows: empty seat flies (spoilage).
- **Threshold rule:** Set AU on the P90 show-up, not the mean: one denied boarding costs several empty seats.

## Guard rails

- No protected attributes or proxies such as nationality
- Denied boarding follows the published priority rules

## Connected flows

- [Catering UC1: Meal quantity forecasting](04-uc1-meal-quantity-forecasting.md)
- [Cargo UC1: Cargo capacity and demand forecasting](06-uc1-cargo-capacity-and-demand-forecasting.md)
- [Ground UC3: Baggage mishandling prediction](02-uc3-baggage-mishandling-prediction.md)
- [Commercial UC1: Demand forecasting for revenue management](05-uc1-demand-forecasting-for-revenue-management.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
