# 02 · UC4 Passenger flow and queue forecasting

[Flows index](../README.md) · [Ground page](../../docs/02-ground-services.md#uc4-passenger-flow-and-queue-forecasting) · [Interactive explorer](../index.html#02-uc4)

> Forecast passengers arriving at check-in and transfer security by 15-minute slot, so counters and lanes open before the queue builds.

![End-to-end swimlane for Passenger flow and queue forecasting](../svg/02-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Season and weekly plan, the day-before forecast, and a rolling live forecast every 15 minutes on the day. |
| Who owns the decision | Terminal duty manager |
| Who else acts | Terminal duty manager: opens counters and lanes<br>Workforce planner: adds staff to the roster<br>Airport operator: runs security lanes and sensors<br>Privacy officer: checks counts stay aggregated |
| Systems touched | DCS, PSS reservations, Airport resource management system, Queue sensor feed |
| Technique | Time-series forecasting by 15-minute slot from bookings, check-in channel mix and show-up curves, corrected live by sensor counts. |
| Maturity, wave, risk | Proven, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Week ahead**<br>Season to week ahead | Passengers arriving per 15-min slot per checkpoint | Departures per slot<br>Booked passengers per flight<br>Share checking in online by route<br>Show-up curve by route and hour<br>Holidays and events | Final loads<br>Delays on the day<br>Sensor counts |
| 2 | **Day before**<br>Day before | Queue wait per slot tomorrow | Passengers already checked in online<br>Transfer volume per bank<br>Everything from stage 1 | Delays on the day<br>Live queue length |
| 3 | **Live operations**<br>Next 30 to 120 min | Wait time in 30, 60 and 120 minutes | Queue length now (counts only)<br>Passengers not yet checked in per flight<br>Inbound transfer arrivals in next hour<br>Lanes and counters open | Late delays and gate changes |
| 4 | **Weekly review**<br>Every week | *No model: rule, review or person* | Error by slot and checkpoint<br>Counts aggregated, no identities kept | · |

## Stage by stage

### 1. Week ahead (Season to week ahead)

- **Who and what:** Terminal duty manager: forecast arrivals per slot and checkpoint.
- **Systems:** PSS reservations, Airport resource management system.
- **Data in:** Schedule and booked loads; Show-up curves by route and time of day; Check-in channel mix.
- **Model:** predicts *Passengers arriving per 15-min slot per checkpoint* with show-up curve times bookings, time-series correction. Output: Arrivals per slot with P80.
- **Decision gate:** Peak above counter capacity? ✓ Plan extra counters and lanes · ✗ Keep counter plan
- **Writes back:** Airport resource management system: counter plan; Airport operator: shared forecast.

### 2. Day before (Day before)

- **Who and what:** Workforce planner: re-forecast with online check-in so far.
- **Systems:** DCS, Workforce management system.
- **Data in:** Online check-in counts; Final schedule; Transfer passengers booked.
- **Model:** predicts *Queue wait per slot tomorrow* with queue model on forecast arrivals. Output: Expected wait minutes per slot.
- **Decision gate:** Wait inside service level? ✓ Keep staffing · ✗ Add staff for the peak
- **Writes back:** Workforce management system: extra shift request.

### 3. Live operations (Next 30 to 120 min)

- **Who and what:** Terminal duty manager: rolling forecast every 15 minutes.
- **Systems:** Queue sensor feed, DCS, AODB.
- **Data in:** Aggregated queue counts; Check-in events now; Inbound transfer arrivals.
- **Model:** predicts *Wait time in 30, 60 and 120 minutes* with short-horizon time-series plus queue model. Output: Wait forecast per checkpoint.
- **Decision gate:** Wait over limit within 60 min? ✓ Open lanes, move staff · ✗ Keep lanes
- **Writes back:** Airport resource management system: lane openings; Queue display: expected wait.

### 4. Weekly review (Every week)

- **Who and what:** Data scientist: forecast error and privacy check.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Actual counts and waits; Sensor data retention log.
- **Model:** none at this step.
- **Decision gate:** Error and privacy in band? ✓ Keep model version · ✗ Retrain, fix data handling
- **Writes back:** Model registry: error per checkpoint.

## Human in the loop and fallback

- **Human in the loop:** The duty manager decides lane and counter openings; the forecast only says when the queue will build.
- **Fallback:** Fixed counter plan by schedule bank and manual queue watching.

## KPIs that move

- **Check-in wait at P90:** Under 15 minutes (illustrative)
- **Transfer security wait:** -20% at peak banks (illustrative)
- **Counter hours per passenger:** -6% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Over-forecast: counters and lanes open for nobody, staff hours wasted.
- **False negative:** Under-forecast: long queues, tight transfers missed and late boarding.
- **Threshold rule:** Open lanes on the P80 forecast before transfer banks, where a queue costs missed connections.

## Guard rails

- Aggregate counts only, no identification
- Retention limits on sensor data
- Shared with the airport under a data agreement

## Connected flows

- [Ground UC2: Ground staff and equipment rostering](02-uc2-ground-staff-and-equipment-rostering.md)
- [Commercial UC3: No-show and overbooking model](05-uc3-no-show-and-overbooking-model.md)
- [Digital UC4: Digital identity and biometric boarding](11-uc4-digital-identity-and-biometric-boarding.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
