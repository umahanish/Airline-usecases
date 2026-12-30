# 09 · UC4 Fatigue risk modelling

[Flows index](../README.md) · [Crew page](../../docs/09-crew-management.md#uc4-fatigue-risk-modelling) · [Interactive explorer](../index.html#09-uc4)

> Score predicted alertness for each pairing, each roster and each extended duty on the day, inside the fatigue risk management system, and learn from crew fatigue reports.

![End-to-end swimlane for Fatigue risk modelling](../svg/09-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Pairing and roster build each month, any duty extension on the day, and every crew fatigue report. |
| Who owns the decision | Fatigue risk manager (safety) |
| Who else acts | Fatigue safety action group: sets thresholds and reviews reports<br>Pairing planner: redesigns pairings above threshold<br>Commander: can refuse a duty for fatigue<br>Aviation authority: oversees the fatigue risk management system |
| Systems touched | Fatigue risk management system, Crew management system, Safety reporting system |
| Technique | Validated bio-mathematical fatigue model (sleep and circadian) scoring duties, bought, not built. |
| Maturity, wave, risk | Proven, Wave 2, Tier 1: flight safety, human always decides |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Pairing design**<br>T-90d to T-45d | Predicted alertness at each point of the duty | Duty start time and length<br>Sectors per duty<br>Time zones crossed<br>Rest opportunity at layover<br>Overlap with the body clock low point | Who flies it<br>Actual sleep<br>Delays |
| 2 | **Roster check**<br>T-45d to T-30d | Cumulative fatigue across the roster | Sequence of pairings for the person<br>Night duties in a row<br>Days off between blocks<br>Early starts after late finishes | Sleep at home<br>Changes after publish |
| 3 | **Duty extension**<br>T-6h to off-block | Alertness at the end of the extended duty | Hours awake at report<br>New duty end time<br>Rest taken before duty<br>Body clock position at landing | Further delays<br>In-flight rest taken |
| 4 | **Fatigue reports**<br>T+1d to T+30d | *No model: rule, review or person* | Reports per pairing<br>Model score on reported duties<br>Flown duty times | · |

## Stage by stage

### 1. Pairing design (T-90d to T-45d)

- **Who and what:** Pairing planner: score alertness on each pairing.
- **Systems:** Fatigue risk management system, Pairing and rostering optimiser.
- **Data in:** Candidate pairings; Time zones crossed; Layover rest and hotel times.
- **Model:** predicts *Predicted alertness at each point of the duty* with bio-mathematical fatigue model. Output: Lowest alertness score per pairing.
- **Decision gate:** Score under fatigue threshold? ✓ Accept the pairing · ✗ Redesign the pairing
- **Writes back:** Crew management system: fatigue score per pairing.

### 2. Roster check (T-45d to T-30d)

- **Who and what:** Roster planner: check fatigue across a person's month.
- **Systems:** Fatigue risk management system, Crew management system.
- **Data in:** Draft roster per crew member; Days off and night duties.
- **Model:** predicts *Cumulative fatigue across the roster* with bio-mathematical model over the sequence. Output: Days below threshold per roster.
- **Decision gate:** Roster under cumulative limit? ✓ Publish the roster · ✗ Swap pairings before publish
- **Writes back:** Crew management system: roster fatigue flag.

### 3. Duty extension (T-6h to off-block)

- **Who and what:** Crew controller: delay extends a duty, re-score alertness.
- **Systems:** Fatigue risk management system, Crew management system.
- **Data in:** Actual report time; New block times; Rest actually taken.
- **Model:** predicts *Alertness at the end of the extended duty* with bio-mathematical model, live times. Output: Alertness at landing vs threshold.
- **Decision gate:** Extension inside the rules? ✓ Controller and commander agree · ✗ Replace crew with standby
- **Writes back:** Crew management system: duty extension record.

### 4. Fatigue reports (T+1d to T+30d)

- **Who and what:** Fatigue safety action group: link crew fatigue reports to pairings.
- **Systems:** Safety reporting system, Fatigue risk management system.
- **Data in:** Crew fatigue reports; Duties actually flown.
- **Model:** none at this step.
- **Decision gate:** Reports match the model? ✓ Keep thresholds · ✗ Safety group changes the rule
- **Writes back:** Fatigue risk management system: threshold change log.

## Human in the loop and fallback

- **Human in the loop:** The fatigue safety action group sets thresholds under authority oversight; planners redesign, controllers and commanders decide extensions, and no score overrides a commander's refusal.
- **Fallback:** Prescriptive flight time limitation tables only, with no extra fatigue scoring.

## KPIs that move

- **Fatigue reports on high-risk pairings:** -30% (illustrative)
- **Pairings above threshold:** Under 1% published (illustrative)
- **Extensions beyond plan:** -15% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Flag a pairing that was safe: redesign cost, an extra layover or crew.
- **False negative:** Miss a fatiguing pairing: a tired crew flies it, a safety risk and an occurrence.
- **Threshold rule:** Fatigue limits are hard safety constraints (Tier 1); set the threshold conservatively and never trade it for cost.

## Guard rails

- Safety management system and authority oversight (Tier 1)
- Validated models only
- Fatigue reports are non-punitive (just culture)
- Commander's fatigue refusal always stands

## Connected flows

- [Crew UC1: Pairing and rostering optimisation](09-uc1-pairing-and-rostering-optimisation.md)
- [Crew UC2: Crew recovery on the day of operations](09-uc2-crew-recovery-on-the-day-of-operations.md)
- [Corporate UC1: Safety report analytics](10-uc1-safety-report-analytics.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
