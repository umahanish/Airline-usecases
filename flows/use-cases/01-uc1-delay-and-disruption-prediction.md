# 01 · UC1 Delay and disruption prediction

[Flows index](../README.md) · [Operations page](../../docs/01-airline-operations.md#uc1-delay-and-disruption-prediction) · [Interactive explorer](../index.html#01-uc1)

> Score every flight for knock-on delay, again at each horizon as better data arrives, and show the controller the top drivers so the score is trusted.

![End-to-end swimlane for Delay and disruption prediction](../svg/01-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Day-before plan batch for tomorrow's flights, then a re-score on every movement message, flow restriction or turnaround event on the day. |
| Who owns the decision | Duty operations controller in the OCC |
| Who else acts | Operations controller: reads alerts and decides the action<br>Hub control: holds or releases connections and stands<br>Flight dispatcher: re-files plans when the slot moves<br>Ops data scientist: owns the model, thresholds and retrain |
| Systems touched | AODB, Flight movement messages, ATC flow restriction feed, Crew management system, Weather service |
| Technique | Gradient-boosted trees on flight-leg features plus graph features for aircraft and crew rotations; a separate model per horizon. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Minutes from scheduled departure |
| Runs in this repo | [Delay service](../../infrastructure/labs/lab-3-stream-and-score.md) in the [infrastructure](../../infrastructure/README.md) platform |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Day-before plan**<br>T-24h to T-6h | Departure delay over 15 min (D15) per flight | Scheduled turn buffer per rotation<br>Legs already flown by the tail that day<br>Crew connection between tails<br>Forecast wind, fog or dust at hub<br>Route and hour delay history<br>Known slot or curfew limits | Inbound actual off-block<br>ATC flow restrictions on the day<br>Turnaround events<br>Final passenger and bag counts |
| 2 | **Day of operations**<br>T-6h to T-120m | Knock-on delay minutes from the inbound rotation | Inbound delay so far on the tail<br>Inbound estimated arrival<br>ATC slot issued for the flight<br>Crew inbound delay<br>Everything from stage 1 | Turnaround task progress<br>Boarding progress<br>Actual off-block time |
| 3 | **Turnaround**<br>T-60m to T-15m | Off-block time (minutes late vs schedule) | Actual on-block time<br>Tasks done and tasks still open<br>Passengers boarded vs checked in<br>Bags loaded vs accepted<br>Minutes to ATC slot | Door closure time<br>Actual off-block<br>Taxi-out time |
| 4 | **Airborne**<br>Off-block to arrival | Arrival delay and misconnects on onward flights | Actual departure delay<br>En route winds and holding at hub<br>Connecting passengers and buffers<br>Stand and gate availability | Actual in-block<br>Passengers who will make it |
| 5 | **After the day**<br>T+24h to T+30d | *No model: rule, review or person* | Precision and recall at the alert threshold<br>Error by hour, route and weather | · |

## Stage by stage

### 1. Day-before plan (T-24h to T-6h)

- **Who and what:** Operations controller: score tomorrow's flights for delay risk.
- **Systems:** AODB, Crew management system, Weather service.
- **Data in:** Tomorrow's schedule and tail plan; Crew pairings; Weather forecast at hub and outstations; Historical delays by route and hour.
- **Model:** predicts *Departure delay over 15 min (D15) per flight* with gradient-boosted classifier, plan features. Output: P(D15) per flight, for example 0.42, with top 3 drivers.
- **Decision gate:** Rotation risk above plan level? ✓ Add buffer or plan a spare tail · ✗ Keep tomorrow's plan
- **Writes back:** AODB: risk flag on tomorrow's flights; Crew management system: tight crew links.

### 2. Day of operations (T-6h to T-120m)

- **Who and what:** Operations controller: re-score on inbound movements and flow rules.
- **Systems:** AODB, ATC flow restriction feed, Flight movement messages.
- **Data in:** Inbound off-block and airborne messages; ATC flow restrictions and slot times; Live weather updates.
- **Model:** predicts *Knock-on delay minutes from the inbound rotation* with gradient-boosted regressor with rotation graph. Output: Expected delay minutes with P80, plus drivers.
- **Decision gate:** Knock-on above alert threshold? ✓ Alert controller with drivers · ✗ Monitor, no alert
- **Writes back:** AODB: delay risk and expected minutes; Event stream: flight at risk (published once).

### 3. Turnaround (T-60m to T-15m)

- **Who and what:** Hub control: predict off-block from live turn progress.
- **Systems:** AODB, DCS, Turnaround event feed.
- **Data in:** Inbound actual on-block; Turnaround task events; Boarding and bag load progress.
- **Model:** predicts *Off-block time (minutes late vs schedule)* with short-horizon regressor on turn events. Output: Estimated off-block time with P80.
- **Decision gate:** Estimated off-block misses slot? ✓ Ask for new slot, start recovery · ✗ Confirm target off-block
- **Writes back:** AODB: estimated off-block time; Flight planning system: slot change request.

### 4. Airborne (Off-block to arrival)

- **Who and what:** Hub control: predict arrival delay and onward misconnects.
- **Systems:** AODB, ACARS, DCS.
- **Data in:** Actual off-block and airborne times; ACARS position and estimated arrival; Onward connections booked.
- **Model:** predicts *Arrival delay and misconnects on onward flights* with regressor plus connection rules. Output: Estimated in-block and misconnect count per flight.
- **Decision gate:** Misconnects above hold limit? ✓ Hold onward flight or fast-track · ✗ Rebook misconnects early
- **Writes back:** AODB: estimated in-block time; DCS: connection protection list.

### 5. After the day (T+24h to T+30d)

- **Who and what:** Ops data scientist: compare predicted and actual delays, retrain.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Actual delays and delay codes; Alerts raised and actions taken.
- **Model:** none at this step.
- **Decision gate:** Precision and drift inside band? ✓ Keep model version · ✗ Drift alert, retrain
- **Writes back:** Model registry: metrics per horizon.

## Human in the loop and fallback

- **Human in the loop:** The controller decides every action; the model only flags and explains. Controllers can mute a driver they know is wrong, and every mute is logged.
- **Fallback:** Rule-based alerts on inbound delay beyond the turn buffer, plus the controller's own watch list.

## KPIs that move

- **On-time performance (D15):** +2 points on alerted flights (illustrative)
- **Knock-on delay minutes:** -8% per day (illustrative)
- **Alert precision:** 60% at the alert threshold (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** False alarm: a spare tail or crew is called for nothing, and too many false alarms teach controllers to ignore the score.
- **False negative:** Missed delay: knock-on spreads through the rotation, connections break and recovery starts late and costs more.
- **Threshold rule:** Set the alert threshold from cost per delay minute vs cost of an action, and cap alerts per controller per hour.

## Guard rails

- Always show the top drivers with the score
- Decision support only, no automatic actions
- No crew member is scored as a person

## Connected flows

- [Operations UC2: Disruption recovery optimisation](01-uc2-disruption-recovery-optimisation.md)
- [Crew UC2: Crew recovery on the day of operations](09-uc2-crew-recovery-on-the-day-of-operations.md)
- [Ground UC3: Baggage mishandling prediction](02-uc3-baggage-mishandling-prediction.md)
- [Customer support UC5: Proactive disruption messaging and rebooking](08-uc5-proactive-disruption-messaging-and-rebooking.md)
- [Ground UC1: Turnaround monitoring with computer vision](02-uc1-turnaround-monitoring-with-computer-vision.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
