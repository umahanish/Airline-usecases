# 09 · UC3 Standby and reserve crew sizing

[Flows index](../README.md) · [Crew page](../../docs/09-crew-management.md#uc3-standby-and-reserve-crew-sizing) · [Interactive explorer](../index.html#09-uc3)

> Forecast how many reserve and standby crew each base needs per rank and day, using aggregate sickness and disruption, then top up the day before.

![End-to-end swimlane for Standby and reserve crew sizing](../svg/09-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Season plan, monthly roster build and a daily check the day before operations. |
| Who owns the decision | Head of crew planning |
| Who else acts | Roster planner: places reserve and standby days<br>Crew controller: calls out standby on the day<br>Finance: sets the reserve cost budget<br>Privacy officer: approves aggregate-only sickness data |
| Systems touched | Crew management system, Data lakehouse, Delay service |
| Technique | Probabilistic forecast of crew absence and disruption call-outs by base, rank and day, with a P90 cover target. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Season plan**<br>T-180d to T-60d | Reserve crew needed per base, rank and day | Duties per base, rank and day<br>Season and holidays<br>Aggregate absence rate by base and month<br>Disruption days last year | This month's absence rate<br>Weather<br>Named crew on standby |
| 2 | **Roster month**<br>T-30d to T-7d | Shortfall risk per base and day | Duties and reserves rostered<br>Leave and training per day<br>Absence rate last 4 weeks (aggregate)<br>Schedule changes since publish | Absences on the day<br>Delays on the day |
| 3 | **Day before**<br>T-24h to T-6h | Standby call-outs expected tomorrow | Absences already reported<br>Standby already used<br>Delay forecast per flight<br>Weather warnings at the hub | Actual call-outs<br>Late absences |
| 4 | **Review**<br>T+1d to T+30d | *No model: rule, review or person* | Call-outs vs forecast<br>Unused standby days<br>Cancellations for lack of crew | · |

## Stage by stage

### 1. Season plan (T-180d to T-60d)

- **Who and what:** Head of crew planning: set reserve level per base and rank.
- **Systems:** Data lakehouse, Crew management system.
- **Data in:** Schedule by base and day; Aggregate sickness history; Disruption history.
- **Model:** predicts *Reserve crew needed per base, rank and day* with probabilistic absence and call-out forecast. Output: Mean and P90 need per day.
- **Decision gate:** P90 need inside budget? ✓ Set reserve days in the plan · ✗ Head of crew approves extra
- **Writes back:** Crew management system: reserve days per base.

### 2. Roster month (T-30d to T-7d)

- **Who and what:** Roster planner: re-forecast against the published roster.
- **Systems:** Crew management system, Data lakehouse.
- **Data in:** Published roster; Leave and training; Recent absence rate (aggregate).
- **Model:** predicts *Shortfall risk per base and day* with updated probabilistic forecast. Output: Probability reserves run out per day.
- **Decision gate:** Cover holds at P90? ✓ Keep standby plan · ✗ Add standby or airport reserves
- **Writes back:** Crew management system: standby duties.

### 3. Day before (T-24h to T-6h)

- **Who and what:** Crew controller: expected call-outs for tomorrow.
- **Systems:** Crew management system, Delay service.
- **Data in:** Absences reported today; Delay forecast for tomorrow; Weather warnings.
- **Model:** predicts *Standby call-outs expected tomorrow* with short-horizon count forecast. Output: Expected call-outs with P90.
- **Decision gate:** Standby left above P90? ✓ Keep the plan · ✗ Ask volunteers for extra standby
- **Writes back:** Crew management system: extra standby duties.

### 4. Review (T+1d to T+30d)

- **Who and what:** Crew planning analyst: compare forecast and actual call-outs.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Actual call-outs; Standby never used; Crew-caused cancellations.
- **Model:** none at this step.
- **Decision gate:** P90 cover held on most days? ✓ Keep model version · ✗ Recalibrate, retrain
- **Writes back:** Model registry: calibration by base.

## Human in the loop and fallback

- **Human in the loop:** Planners set reserve days and the head of crew planning approves anything above budget; crew controllers decide every call-out.
- **Fallback:** Fixed reserve ratio per base and rank (for example a set share of duties) with manual top-ups.

## KPIs that move

- **Reserve cost:** -6% (illustrative)
- **Crew-caused cancellations:** Under 1 per 1,000 flights (illustrative)
- **Standby used:** 62% of standby days (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Forecast too high: paid standby crew sit at home, reserve cost rises.
- **False negative:** Forecast too low: no crew on a bad day, flights cancel and passengers strand.
- **Threshold rule:** Size to the P90 call-out, not the mean: one crew-caused cancellation costs more than several idle standby days.

## Guard rails

- Sickness data is health data: aggregate only, never per person
- PDPPL and GDPR for crew data
- Standby rules from the crew agreement

## Connected flows

- [Crew UC1: Pairing and rostering optimisation](09-uc1-pairing-and-rostering-optimisation.md)
- [Crew UC2: Crew recovery on the day of operations](09-uc2-crew-recovery-on-the-day-of-operations.md)
- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
