# 01 · UC2 Disruption recovery optimisation

[Flows index](../README.md) · [Operations page](../../docs/01-airline-operations.md#uc2-disruption-recovery-optimisation) · [Interactive explorer](../index.html#01-uc2)

> When a flight breaks, propose the cheapest legal recovery plan for aircraft and passengers in minutes, with crew legality checked by the crew system.

![End-to-end swimlane for Disruption recovery optimisation](../svg/01-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | The delay model flags a disruption, or a flight is cancelled, diverted or loses its aircraft to a technical fault. |
| Who owns the decision | Duty operations controller in the OCC |
| Who else acts | Operations controller: picks and approves the recovery plan<br>Crew controller: confirms crew legality in the crew system<br>Hub control: re-plans gates, stands and connections<br>Customer service lead: owns rebooking and care |
| Systems touched | AODB, Crew management system, PSS reservations, DCS, Recovery optimiser |
| Technique | Mixed-integer optimisation for tail swaps, delays and cancellations, with ML that shrinks the search space to likely actions. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 4: internal |
| Clock | Minutes from scheduled departure |
| Runs in this repo | [Recovery optimiser](../../infrastructure/labs/lab-4-recovery-optimiser.md) in the [infrastructure](../../infrastructure/README.md) platform |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Disruption detected**<br>T-6h to T-120m | Flights hit by the knock-on in the next 12 hours | Flights flagged by the delay model<br>Tails on the ground and spares<br>Curfew and slot limits<br>Rotation of the disrupted tail | Which plan the controller picks<br>Crew legality of each option<br>Passenger choices on rebooking |
| 2 | **Recovery options**<br>T-120m to T-60m | Recovery actions likely in the best plan | Spare aircraft by type and position<br>Crew duty time left<br>Passengers and connections per flight<br>Cost per delay minute and per cancel | Actual crew sign-on<br>Later weather or ATC change |
| 3 | **Controller approval**<br>T-60m to T-45m | *No model: rule, review or person* | Cost and delay of each plan<br>Crew legality pass or fail<br>Gates and stands free | Passenger show-up on new flights |
| 4 | **Passenger recovery**<br>T-45m to off-block | Best rebooking per misconnected passenger | Misconnects under the new plan<br>Seats free on later flights<br>Passenger cabin and tier | Who accepts the new option<br>Hotel need overnight |
| 5 | **Post-event review**<br>T+24h to T+30d | *No model: rule, review or person* | Actual vs planned cost<br>Plans the controller rejected and why | · |

## Stage by stage

### 1. Disruption detected (T-6h to T-120m)

- **Who and what:** Operations controller: size the disruption from the delay alert.
- **Systems:** AODB, Event stream.
- **Data in:** Delay predictions per flight; Aircraft status and technical faults; Airport curfews and slots.
- **Model:** predicts *Flights hit by the knock-on in the next 12 hours* with rotation graph propagation of delay scores. Output: Set of affected flights with expected delay.
- **Decision gate:** Delay beyond the turn buffers? ✓ Open a recovery scenario · ✗ Absorb in the turnaround
- **Writes back:** AODB: disruption case opened; Event stream: recovery scenario started.

### 2. Recovery options (T-120m to T-60m)

- **Who and what:** Recovery optimiser (automatic): solve tail swaps, delays and cancels.
- **Systems:** Recovery optimiser, AODB, Crew management system.
- **Data in:** Live schedule and tail plan; Crew duty times; Passenger itineraries and connections.
- **Model:** predicts *Recovery actions likely in the best plan* with ML action pruning, then mixed-integer solve. Output: Top 3 plans ranked by total cost (illustrative).
- **Decision gate:** Plan crew-legal and in curfew? ✓ Send plan to the controller · ✗ Drop plan, show next option
- **Writes back:** Recovery optimiser: ranked plans with cost; Crew management system: legality check request.

### 3. Controller approval (T-60m to T-45m)

- **Who and what:** Operations controller: approve one plan, crew system confirms.
- **Systems:** AODB, Crew management system.
- **Data in:** Ranked plans; Crew legality result; Hub stand and gate plan.
- **Model:** none at this step.
- **Decision gate:** Controller approves the plan? ✓ Publish recovery plan · ✗ Re-solve with new limits
- **Writes back:** AODB: new tail assignment and times; Crew management system: crew swap.

### 4. Passenger recovery (T-45m to off-block)

- **Who and what:** Customer service lead: rebook passengers on the new plan.
- **Systems:** PSS reservations, DCS.
- **Data in:** New schedule; Passenger itineraries; Seat availability on alternatives.
- **Model:** predicts *Best rebooking per misconnected passenger* with assignment optimiser with arrival delay cost. Output: Rebooking per PNR with arrival delay.
- **Decision gate:** Every misconnect rebooked? ✓ Send options before the gate · ✗ Queue for agents, hotel and care
- **Writes back:** PSS: rebooked itineraries; DCS: re-accommodation list.

### 5. Post-event review (T+24h to T+30d)

- **Who and what:** Ops research analyst: compare plan cost with actual cost.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Actual delays, cancels and compensation; Plans offered and plan chosen.
- **Model:** none at this step.
- **Decision gate:** Cost model within band? ✓ Keep cost weights · ✗ Recalibrate cost model
- **Writes back:** Model registry: pruning model metrics; Recovery optimiser: cost weights version.

## Human in the loop and fallback

- **Human in the loop:** The optimiser proposes and never executes. The controller approves each plan and the crew system has the last word on crew legality.
- **Fallback:** Manual recovery by the controller with standard playbooks (delay, swap, cancel the shortest round trip).

## KPIs that move

- **Recovery decision time:** From 40 to 10 minutes (illustrative)
- **Cancellations per disruption:** -15% (illustrative)
- **Passenger compensation cost:** -10% per disruption day (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Over-react: swap or cancel when a delay would have done, extra cost and passengers moved for nothing.
- **False negative:** Under-react: keep the plan, delay grows, curfew is hit and the cancel comes later and costs more.
- **Threshold rule:** Open a scenario once expected knock-on cost beats the swap cost; crew legality and curfews are hard limits, never penalties.

## Guard rails

- Crew legality and rest rules are hard constraints
- Curfews and slots are hard constraints
- If it assigned crew it would move to Tier 2

## Connected flows

- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)
- [Crew UC2: Crew recovery on the day of operations](09-uc2-crew-recovery-on-the-day-of-operations.md)
- [Customer support UC5: Proactive disruption messaging and rebooking](08-uc5-proactive-disruption-messaging-and-rebooking.md)
- [Loyalty UC5: Service recovery after disruption](12-uc5-service-recovery-after-disruption.md)
- [Catering UC1: Meal quantity forecasting](04-uc1-meal-quantity-forecasting.md)
- [Cargo UC1: Cargo capacity and demand forecasting](06-uc1-cargo-capacity-and-demand-forecasting.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
