# 02 · UC3 Baggage mishandling prediction

[Flows index](../README.md) · [Ground page](../../docs/02-ground-services.md#uc3-baggage-mishandling-prediction) · [Interactive explorer](../index.html#02-uc3)

> Score each transfer bag for missing its onward flight, again as the inbound flight and the sorter move, and fast-track the risky ones.

![End-to-end swimlane for Baggage mishandling prediction](../svg/02-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Bag source message for a transfer bag at the hub, then a re-score on inbound estimated arrival and each sort scan. Window is relative to the onward flight. |
| Who owns the decision | Baggage control supervisor at the hub |
| Who else acts | Baggage controller: watches the hot-bag list<br>Tail-to-tail driver: takes risky bags straight to the aircraft<br>Load supervisor: closes the hold and reconciles<br>Customer service: tells passengers about delayed bags |
| Systems touched | BRS (baggage reconciliation), Baggage sorting system, AODB, DCS |
| Technique | Classification on connection time, terminal distance, belt load and scan events, then a rule to fast-track risky bags. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Bag tagged at origin**<br>T-24h to T-6h | Bag misses the onward flight (planned view) | Scheduled connection time vs minimum<br>Terminal and stand distance<br>Inbound route on-time history<br>Priority or standard tag | Inbound actual arrival<br>Belt load on arrival<br>Sort scan times |
| 2 | **Inbound airborne**<br>T-180m to T-90m | Bag misses onward flight given inbound arrival | Real connection time left<br>Inbound stand to outbound stand distance<br>Bag's container position in hold<br>Transfer bags on the inbound | Sort scan times<br>Sorter faults<br>Passenger makes the flight |
| 3 | **Sort and make-up**<br>T-90m to T-45m | Bag reaches make-up before it closes | Last scan point and time<br>Belt load now<br>Sorter faults on the route<br>Minutes to make-up close | Final loaded status |
| 4 | **Hold close**<br>T-45m to T-15m | *No model: rule, review or person* | Bags loaded vs accepted<br>Passengers boarded<br>Bags still in the sorter | Bag arrival at destination |
| 5 | **After arrival**<br>T+24h to T+30d | *No model: rule, review or person* | Recall on missed bags<br>Fast-track success rate | · |

## Stage by stage

### 1. Bag tagged at origin (T-24h to T-6h)

- **Who and what:** Baggage controller: score the planned connection.
- **Systems:** BRS (baggage reconciliation), DCS.
- **Data in:** Bag source messages; Passenger itinerary; Scheduled times of both flights.
- **Model:** predicts *Bag misses the onward flight (planned view)* with gradient-boosted classifier. Output: P(miss) per bag, for example 0.18.
- **Decision gate:** Connection risk high? ✓ Flag for short-connection handling · ✗ Normal transfer flow
- **Writes back:** BRS: transfer risk flag per bag.

### 2. Inbound airborne (T-180m to T-90m)

- **Who and what:** Baggage controller: re-score with inbound arrival estimate.
- **Systems:** AODB, BRS (baggage reconciliation).
- **Data in:** Inbound estimated in-block; Inbound stand; Container load list.
- **Model:** predicts *Bag misses onward flight given inbound arrival* with same classifier, live features. Output: Hot-bag list ranked by P(miss).
- **Decision gate:** Bag at risk of missing? ✓ Tail-to-tail fast-track · ✗ Normal sort
- **Writes back:** BRS: hot-bag list; Ground handling dispatch system: tail-to-tail task.

### 3. Sort and make-up (T-90m to T-45m)

- **Who and what:** Baggage controller: track the bag through the sorter.
- **Systems:** Baggage sorting system, BRS (baggage reconciliation).
- **Data in:** Sort scan events; Sorter faults and belt load; Make-up close time.
- **Model:** predicts *Bag reaches make-up before it closes* with short-horizon classifier on scans. Output: P(late at make-up) per bag.
- **Decision gate:** Bag on time for make-up? ✓ Load as normal · ✗ Manual run to the aircraft
- **Writes back:** BRS: manual run instruction.

### 4. Hold close (T-45m to T-15m)

- **Who and what:** Load supervisor: reconcile bags with boarded passengers.
- **Systems:** BRS (baggage reconciliation), DCS.
- **Data in:** Loaded bag scans; Boarded passenger list.
- **Model:** none at this step.
- **Decision gate:** Bag on board with passenger? ✓ Close the hold · ✗ Rush tag on next flight, notify
- **Writes back:** BRS: rush tag and next flight; Customer messaging: delayed bag notice.

### 5. After arrival (T+24h to T+30d)

- **Who and what:** Baggage analyst: compare scores with mishandled reports.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Mishandled bag reports; Fast-track actions taken.
- **Model:** none at this step.
- **Decision gate:** Recall inside band? ✓ Keep model version · ✗ Drift alert, retrain
- **Writes back:** Model registry: recall by connection type.

## Human in the loop and fallback

- **Human in the loop:** The baggage controller decides which bags get a tail-to-tail run; the load supervisor alone closes the hold.
- **Fallback:** Fixed rule: fast-track every bag with a connection under the minimum plus a buffer.

## KPIs that move

- **Mishandled bags per 1,000 pax:** From 4.0 to 3.2 (illustrative)
- **Claims cost:** -15% (illustrative)
- **Tail-to-tail runs per day:** Flat while misses fall (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Fast-track a bag that would have made it: one wasted tail-to-tail run and driver time.
- **False negative:** Bag left behind: delivery cost, claim, an unhappy passenger and a service recovery cost.
- **Threshold rule:** Fast-track at a low P(miss) while runs are cheap, and cap runs by the drivers on shift.

## Guard rails

- Bag tags carry names: data minimisation
- Hold reconciliation rules unchanged

## Connected flows

- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)
- [Commercial UC3: No-show and overbooking model](05-uc3-no-show-and-overbooking-model.md)
- [Customer support UC5: Proactive disruption messaging and rebooking](08-uc5-proactive-disruption-messaging-and-rebooking.md)
- [Customer support UC3: Complaint and claim triage (EU261 and similar)](08-uc3-complaint-and-claim-triage-eu261-and-similar.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
