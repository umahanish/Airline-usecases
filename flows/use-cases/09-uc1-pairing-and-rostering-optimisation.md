# 09 · UC1 Pairing and rostering optimisation

[Flows index](../README.md) · [Crew page](../../docs/09-crew-management.md#uc1-pairing-and-rostering-optimisation) · [Interactive explorer](../index.html#09-uc1)

> Build legal pairings for every flight, roster them to named pilots and cabin crew, then repair the roster as the month changes, all inside flight time limitations and the crew agreement.

![End-to-end swimlane for Pairing and rostering optimisation](../svg/09-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Monthly planning cycle once the schedule for the month is frozen, then every schedule change or crew absence until the day before. |
| Who owns the decision | Head of crew planning |
| Who else acts | Pairing planner: sets cost weights and fixes uncovered flights<br>Roster planner: reviews and publishes the roster<br>Crew member: submits bids and preferences<br>Union representative: agrees fairness and rule settings |
| Systems touched | Crew management system, Pairing and rostering optimiser, Schedule database, Crew app |
| Technique | Operations research, not deep learning: column generation and integer programming for pairings, then a rostering optimiser that assigns them to named crew. |
| Maturity, wave, risk | Proven, Wave 1, Tier 2: people decisions or EU AI Act high-risk |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Pairing build**<br>T-90d to T-45d | Lowest-cost legal pairing set covering every flight | Flights, block times and aircraft type<br>Crew bases and complements<br>Duty and rest rules<br>Hotel and transport cost per layover<br>Fatigue score per pairing (UC4) | Which named crew are available<br>Bids and leave<br>Sickness and day-of delays |
| 2 | **Roster build**<br>T-45d to T-30d | Roster per crew member meeting rules and bids | Qualifications, type ratings and recency<br>Leave, training and days off<br>Bids and seniority rules<br>Hours flown in last 28 days and year | Sick calls<br>Schedule changes after publish<br>Delays on the day |
| 3 | **Roster changes**<br>T-30d to T-24h | Fewest changes that keep the roster legal | Changed flights and pairings<br>Who is absent<br>Hours left before limits<br>Standby crew available | Day-of delays<br>Sick calls on the day |
| 4 | **Month review**<br>T+1d to T+30d | *No model: rule, review or person* | Block hours per crew member<br>Deadheads and hotel nights<br>Bids met by base and rank | · |

## Stage by stage

### 1. Pairing build (T-90d to T-45d)

- **Who and what:** Pairing planner: cover every flight with legal pairings.
- **Systems:** Pairing and rostering optimiser, Schedule database.
- **Data in:** Frozen schedule and aircraft types; Flight time limitation rules; Hotel and deadhead costs; Fatigue scores per pairing.
- **Model:** predicts *Lowest-cost legal pairing set covering every flight* with column generation + integer program. Output: Cost, deadheads and hotel nights per solution.
- **Decision gate:** Every flight covered legally? ✓ Publish pairings to rostering · ✗ Planner fixes uncovered flights
- **Writes back:** Crew management system: pairing set for the month.

### 2. Roster build (T-45d to T-30d)

- **Who and what:** Roster planner: assign pairings to named crew.
- **Systems:** Pairing and rostering optimiser, Crew management system.
- **Data in:** Crew qualifications and licences; Leave and training blocks; Bids and preferences.
- **Model:** predicts *Roster per crew member meeting rules and bids* with rostering optimiser with fairness terms. Output: Bids met and hours spread per crew group.
- **Decision gate:** Legal and fairness checks pass? ✓ Planner publishes the roster · ✗ Re-solve with relaxed bids
- **Writes back:** Crew management system: published roster; Crew app: roster to each crew member.

### 3. Roster changes (T-30d to T-24h)

- **Who and what:** Roster planner: repair roster after changes and absences.
- **Systems:** Crew management system, Pairing and rostering optimiser.
- **Data in:** Schedule changes; Absences and swaps; Standby pool.
- **Model:** predicts *Fewest changes that keep the roster legal* with roster repair optimiser. Output: Changes per crew member and cost.
- **Decision gate:** Change legal and agreed? ✓ Apply roster change · ✗ Keep roster, cover with standby
- **Writes back:** Crew management system: roster change; Crew app: change notice.

### 4. Month review (T+1d to T+30d)

- **Who and what:** Head of crew planning: compare planned and flown productivity.
- **Systems:** Data lakehouse, BI dashboards.
- **Data in:** Flown duties; Roster changes; Bids met by group.
- **Model:** none at this step.
- **Decision gate:** Cost and fairness in band? ✓ Keep cost weights · ✗ Retune weights with the union
- **Writes back:** Optimiser: cost weights for next month.

## Human in the loop and fallback

- **Human in the loop:** Planners publish every roster and every change; the crew management system's legality check has the last word and cannot be overridden by the optimiser.
- **Fallback:** Last month's pairing pattern rolled forward and manual rostering by planners with the legality checker.

## KPIs that move

- **Block hours per crew member:** +3% per month (illustrative)
- **Deadheads:** -10% (illustrative)
- **Hotel nights:** -5% (illustrative)
- **Bids met:** 78% of crew (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Roster that looks cheap but is fragile: a delay pushes crew over limits and flights cancel.
- **False negative:** Roster with too much slack: extra crew, hotel nights and pay for no reason.
- **Threshold rule:** Legality and fatigue rules are hard constraints, never weights; add buffer on pairings where delays are likely.

## Guard rails

- Flight time limitations and fatigue rules are hard constraints
- Union agreement rules built in
- Named-crew allocation is EU AI Act high-risk (Tier 2)
- Bias and fairness checks by group

## Connected flows

- [Commercial UC5: Network and schedule planning simulation](05-uc5-network-and-schedule-planning-simulation.md)
- [Crew UC3: Standby and reserve crew sizing](09-uc3-standby-and-reserve-crew-sizing.md)
- [Crew UC4: Fatigue risk modelling](09-uc4-fatigue-risk-modelling.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
