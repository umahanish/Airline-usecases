# 02 · UC2 Ground staff and equipment rostering

[Flows index](../README.md) · [Ground page](../../docs/02-ground-services.md#uc2-ground-staff-and-equipment-rostering) · [Interactive explorer](../index.html#02-uc2)

> Forecast staff and vehicle demand by hour and skill, then build fair, legal shifts that a manager approves.

![End-to-end swimlane for Ground staff and equipment rostering](../svg/02-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Season schedule publish, the roster cycle (every 4 weeks), the day-before check and live shortfalls on the day. |
| Who owns the decision | Ground workforce planning manager |
| Who else acts | Workforce planner: runs the forecast and roster solve<br>Ground operations manager: approves the roster<br>Duty dispatcher: moves teams and vehicles on the day<br>Staff representative: reviews fairness rules |
| Systems touched | Workforce management system, AODB, PSS reservations, Ground handling dispatch system |
| Technique | Demand forecasting by hour and skill, then shift optimisation under labour law and fairness rules. |
| Maturity, wave, risk | Proven, Wave 1, Tier 2: people decisions or EU AI Act high-risk |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Season plan**<br>Season ahead | Staff hours needed per hour and skill | Flights per hour by aircraft type<br>Task minutes per turn type<br>Seasonal load factors<br>Skills needed per task | Actual loads<br>Schedule changes<br>Sickness and leave |
| 2 | **Roster build**<br>6 to 2 weeks ahead | Shift pattern that meets demand at least cost | Demand per hour and skill<br>Contract hours and rest rules<br>Approved leave<br>Past overtime share per person | Sickness on the day<br>Late schedule changes |
| 3 | **Day before**<br>Day before | Staff and vehicles needed per hour tomorrow | Booked passengers per flight<br>Bags forecast per flight<br>Flights added or cancelled<br>Staff available tomorrow | Delays on the day<br>Actual show-ups |
| 4 | **Day of operations**<br>Next 2 hours, rolling | Team or vehicle shortfall in next 2 hours | Flights arriving in next 2 hours<br>Delays and stand changes<br>Staff and vehicles free now<br>Vehicles out of service | New delays after now |
| 5 | **Roster review**<br>Every 4 weeks | *No model: rule, review or person* | Forecast error by hour and skill<br>Overtime share by group | · |

## Stage by stage

### 1. Season plan (Season ahead)

- **Who and what:** Workforce planner: forecast hours needed per skill.
- **Systems:** Workforce management system, AODB.
- **Data in:** Season schedule; Task standards per aircraft type; Historical loads by route.
- **Model:** predicts *Staff hours needed per hour and skill* with time-series forecast plus task standards. Output: Hours per hour, per skill, with P80.
- **Decision gate:** Headcount covers P80 demand? ✓ Keep contracts · ✗ Hire or add temporary staff
- **Writes back:** Workforce management system: demand curve per skill.

### 2. Roster build (6 to 2 weeks ahead)

- **Who and what:** Workforce planner: solve shifts and publish after approval.
- **Systems:** Workforce management system.
- **Data in:** Demand curve; Staff contracts and skills; Leave requests.
- **Model:** predicts *Shift pattern that meets demand at least cost* with shift optimiser with fairness constraints. Output: Coverage, cost and fairness per roster.
- **Decision gate:** Roster legal, fair, approved? ✓ Publish the roster · ✗ Re-solve with changes
- **Writes back:** Workforce management system: published roster.

### 3. Day before (Day before)

- **Who and what:** Workforce planner: re-forecast with bookings and sickness.
- **Systems:** Workforce management system, PSS reservations.
- **Data in:** Tomorrow's bookings and bag forecast; Schedule changes; Sickness reported.
- **Model:** predicts *Staff and vehicles needed per hour tomorrow* with short-horizon forecast. Output: Gap per hour and skill vs roster.
- **Decision gate:** Gap above tolerance? ✓ Offer overtime or move staff · ✗ Keep the roster
- **Writes back:** Workforce management system: overtime offers.

### 4. Day of operations (Next 2 hours, rolling)

- **Who and what:** Duty dispatcher: predict team and vehicle shortfall.
- **Systems:** Ground handling dispatch system, AODB.
- **Data in:** Live flight times; Staff signed on; Vehicle status.
- **Model:** predicts *Team or vehicle shortfall in next 2 hours* with rolling forecast against live allocation. Output: Shortfall per hour and skill.
- **Decision gate:** Shortfall in next 2 hours? ✓ Dispatcher moves team or vehicle · ✗ Keep allocation
- **Writes back:** Ground handling dispatch system: team moves (by dispatcher).

### 5. Roster review (Every 4 weeks)

- **Who and what:** Workforce planner: forecast accuracy and fairness review.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Actual task hours; Overtime and swaps by group.
- **Model:** none at this step.
- **Decision gate:** Error and fairness in band? ✓ Keep model and rules · ✗ Retrain, review fairness rules
- **Writes back:** Model registry: accuracy and fairness report.

## Human in the loop and fallback

- **Human in the loop:** A manager approves every roster and the dispatcher makes every move on the day; staff can contest shifts through the normal process.
- **Fallback:** Last approved roster pattern rolled forward, with manual overtime calls.

## KPIs that move

- **Labour cost per turn:** -5% (illustrative)
- **Service level (tasks on time):** 96% (illustrative)
- **Overtime spread across staff:** Within 10% between groups (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Over-forecast: too many staff rostered, idle paid hours and higher cost per turn.
- **False negative:** Under-forecast: too few staff at a peak, turns run late, overtime and tired staff.
- **Threshold rule:** Roster to P80 demand at peaks, cover the rest with flexible overtime; never breach rest rules to close a gap.

## Guard rails

- Labour law and rest rules are hard constraints
- Fairness checks and logging (Tier 2)
- Humans approve rosters
- No scoring of individual staff

## Connected flows

- [Ground UC4: Passenger flow and queue forecasting](02-uc4-passenger-flow-and-queue-forecasting.md)
- [Ground UC1: Turnaround monitoring with computer vision](02-uc1-turnaround-monitoring-with-computer-vision.md)
- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
