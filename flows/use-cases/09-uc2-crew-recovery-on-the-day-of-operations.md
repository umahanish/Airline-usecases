# 09 · UC2 Crew recovery on the day of operations

[Flows index](../README.md) · [Crew page](../../docs/09-crew-management.md#uc2-crew-recovery-on-the-day-of-operations) · [Interactive explorer](../index.html#09-uc2)

> Spot duties that will break legal limits if a delay grows, propose legal crew and standby swaps, and check legality again at report time.

![End-to-end swimlane for Crew recovery on the day of operations](../svg/09-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Delay prediction or a published delay, a sick call, or a crew member running out of duty time on the day. |
| Who owns the decision | Crew controller on duty |
| Who else acts | Crew controller: approves or rejects every swap<br>Operations controller: decides delays and cancellations<br>Commander: can refuse an extended duty for fatigue<br>Standby crew: called out by the crew controller |
| Systems touched | Crew management system, Crew recovery optimiser, Delay service, Crew app |
| Technique | Recovery optimiser over legal swaps, with an ML model that prunes candidate crews so the solver answers in minutes. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 2: people decisions or EU AI Act high-risk |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Day before**<br>T-24h to T-6h | Duty exceeds legal limit if delays come | Planned duty length vs limit<br>Rest before the duty<br>Delay forecast for inbound flights<br>Weather and slot outlook | Actual delays<br>Sick calls on the day<br>Final departure times |
| 2 | **Day of operations**<br>T-6h to T-60m | Legal swap plan with lowest disruption cost | New departure times<br>Duty time used and left per crew<br>Crew position and hotel<br>Standby crew and their limits<br>Qualifications per aircraft type | Further delays<br>Crew sick at report |
| 3 | **Report time**<br>T-60m to T-15m | *No model: rule, review or person* | Actual report time<br>Planned duty with latest times<br>Rest actually taken | Delays after departure |
| 4 | **After ops**<br>T+1d to T+30d | *No model: rule, review or person* | Swaps approved vs rejected<br>Best option dropped by pruning<br>Recovery time | · |

## Stage by stage

### 1. Day before (T-24h to T-6h)

- **Who and what:** Crew controller: flag duties at risk of breaking limits.
- **Systems:** Crew management system, Delay service.
- **Data in:** Tomorrow's duties; Delay forecast per flight; Weather outlook.
- **Model:** predicts *Duty exceeds legal limit if delays come* with classifier on duty buffer and delay forecast. Output: Risk per duty, for example 0.3.
- **Decision gate:** Duty at high risk? ✓ Pre-plan a standby swap · ✗ No action
- **Writes back:** Crew control: at-risk duty list.

### 2. Day of operations (T-6h to T-60m)

- **Who and what:** Crew controller: propose legal swaps after a delay.
- **Systems:** Crew recovery optimiser, Crew management system, Crew app.
- **Data in:** Published delays; Live crew positions and legality; Standby pool.
- **Model:** predicts *Legal swap plan with lowest disruption cost* with optimiser, ML prunes candidate crews. Output: Ranked swap plans with cost and delay.
- **Decision gate:** Controller approves the swap? ✓ Apply swap, notify crew · ✗ Next option or delay flight
- **Writes back:** Crew management system: roster change; Crew app: duty change notice.

### 3. Report time (T-60m to T-15m)

- **Who and what:** Crew controller: final legality check at sign-on.
- **Systems:** Crew management system.
- **Data in:** Actual report time; Latest departure estimate.
- **Model:** none at this step.
- **Decision gate:** Crew legal for the full duty? ✓ Crew signs on · ✗ Call standby, hold flight
- **Writes back:** Crew management system: sign-on record.

### 4. After ops (T+1d to T+30d)

- **Who and what:** Crew planning analyst: check swaps and pruning quality.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Swaps proposed and taken; Crew-caused cancellations.
- **Model:** none at this step.
- **Decision gate:** Pruning kept best options? ✓ Keep model version · ✗ Retrain the pruning model
- **Writes back:** Model registry: pruning recall.

## Human in the loop and fallback

- **Human in the loop:** The crew controller approves every swap and call-out; the legality check runs again at sign-on and the commander can still refuse for fatigue.
- **Fallback:** Controllers recover by hand with the crew management system's legality checker and the standby list.

## KPIs that move

- **Crew-caused cancellations:** -20% (illustrative)
- **Recovery time per disruption:** 15 minutes, was 45 (illustrative)
- **Standby call-outs:** -8% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Flag a duty that would have been fine: a standby called early and paid for nothing.
- **False negative:** Miss a duty that breaks limits: illegal or cancelled flight and a stranded aircraft.
- **Threshold rule:** Legality is a hard constraint, never traded for cost; set the risk threshold low, a standby call is cheaper.

## Guard rails

- Never break flight time limitations
- Human controller approves every swap
- Named-crew allocation is EU AI Act high-risk (Tier 2)

## Connected flows

- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)
- [Operations UC2: Disruption recovery optimisation](01-uc2-disruption-recovery-optimisation.md)
- [Crew UC3: Standby and reserve crew sizing](09-uc3-standby-and-reserve-crew-sizing.md)
- [Crew UC4: Fatigue risk modelling](09-uc4-fatigue-risk-modelling.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
