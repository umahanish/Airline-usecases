# 03 · UC1 Predictive maintenance on aircraft systems

[Flows index](../README.md) · [Engineering page](../../docs/03-engineering-mro.md#uc1-predictive-maintenance-on-aircraft-systems) · [Interactive explorer](../index.html#03-uc1)

> Predict component failures from sensor trends at three horizons, so an inspection and the part are ready before the fault grounds the aircraft.

![End-to-end swimlane for Predictive maintenance on aircraft systems](../svg/03-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Daily fleet health batch on condition monitoring data, plus live fault messages from aircraft in flight. |
| Who owns the decision | Maintenance control duty engineer |
| Who else acts | Reliability engineer: reviews alerts and sets thresholds<br>Maintenance control: plans the inspection slot<br>Certifying engineer: does the task and signs off<br>Operations controller: plans a swap if the tail must stop |
| Systems touched | Aircraft condition monitoring, MIS (maintenance information system), ACARS, ERP stores |
| Technique | Anomaly detection and failure prediction on sensor time series, one model per component family and horizon. |
| Maturity, wave, risk | Proven, Wave 1, Tier 1: flight safety, human always decides |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Fleet health watch**<br>Next 30 days | Unscheduled removal within 30 days | Sensor trend slope and anomaly score<br>Hours and cycles since install<br>Shop history of this serial<br>Hot, dusty operating hours share<br>Fleet removal rate for the part | Next flights' fault messages<br>Inspection findings<br>Shop teardown result |
| 2 | **Alert triage**<br>Next 10 flights | Component fails within the next 10 flights | Latest sensor values and anomaly<br>Flights before next hub night stop<br>Part on hand at hub<br>MEL dispatch relief for the item | Actual failure time<br>Root cause |
| 3 | **In-flight fault**<br>Current flight | Fault needs action before next departure | Fault codes this flight<br>Same code on this tail recently<br>Destination station capability<br>Part on hand at destination | Engineer's finding on arrival<br>Whether it clears on reset |
| 4 | **Fix and sign-off**<br>During ground time | *No model: rule, review or person* | Finding confirmed or no fault found<br>Part removed and fitted | Shop teardown result |
| 5 | **Learning loop**<br>Every month | *No model: rule, review or person* | Precision at the alert threshold<br>Failures with no alert | · |

## Stage by stage

### 1. Fleet health watch (Next 30 days)

- **Who and what:** Reliability engineer: daily risk scan across the fleet.
- **Systems:** Aircraft condition monitoring, MIS (maintenance information system).
- **Data in:** Sensor trends per flight; Component install dates and hours; Removal and shop findings history.
- **Model:** predicts *Unscheduled removal within 30 days* with survival model on sensor features. Output: Risk per component, for example 0.35.
- **Decision gate:** Risk above planning level? ✓ Add inspection to next check · ✗ Keep monitoring
- **Writes back:** MIS: inspection task request; ERP stores: part demand signal.

### 2. Alert triage (Next 10 flights)

- **Who and what:** Maintenance control: decide pull now or inspect and watch.
- **Systems:** MIS (maintenance information system), Aircraft condition monitoring, ERP stores.
- **Data in:** Short-horizon risk; Tail schedule for next days; Part stock by station.
- **Model:** predicts *Component fails within the next 10 flights* with gradient-boosted classifier on recent trends. Output: P(fail), for example 0.70, with expected cost.
- **Decision gate:** Expected AOG cost above pull? ✓ Pull part at hub night stop · ✗ Inspect only, watch trend
- **Writes back:** MIS: work order for the removal; ERP stores: part reservation.

### 3. In-flight fault (Current flight)

- **Who and what:** Maintenance control: fault message received from the aircraft.
- **Systems:** ACARS, MIS (maintenance information system).
- **Data in:** Live fault and warning messages; Flight phase and destination.
- **Model:** predicts *Fault needs action before next departure* with classifier on fault codes and history. Output: P(action needed) and likely task.
- **Decision gate:** Action likely before next leg? ✓ Meet aircraft with part and staff · ✗ Log for review on arrival
- **Writes back:** MIS: pre-arrival work order; AODB: technical hold risk.

### 4. Fix and sign-off (During ground time)

- **Who and what:** Certifying engineer: do the approved task and sign off.
- **Systems:** MIS (maintenance information system).
- **Data in:** Work order and manual task; Part fitted and serial.
- **Model:** none at this step.
- **Decision gate:** Task signed off per manual? ✓ Release to service · ✗ Aircraft stays, swap planned
- **Writes back:** MIS: signed task and removal record; AODB: aircraft serviceable or not.

### 5. Learning loop (Every month)

- **Who and what:** Reliability engineer: label alerts with findings, retrain.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Shop teardown findings; No fault found rate; Missed failures.
- **Model:** none at this step.
- **Decision gate:** Precision and recall in band? ✓ Keep model version · ✗ Retrain, review threshold
- **Writes back:** Model registry: metrics per component.

## Human in the loop and fallback

- **Human in the loop:** Engineering decides every inspection or removal and certifying staff sign off. A prediction can add a task, never remove or delay one.
- **Fallback:** The approved maintenance programme, fault isolation and MEL as today.

## KPIs that move

- **Technical delays per 100 departures:** -15% (illustrative)
- **AOG hours:** -20% on covered components (illustrative)
- **No fault found removals:** Under 20% of alert pulls (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** False alarm: a good part pulled, part and labour cost, maybe a no fault found shop visit.
- **False negative:** Missed failure: aircraft on ground away from base, delays, cancels and passengers stranded.
- **Threshold rule:** Pull when P(fail) times AOG cost beats pull cost; the model never replaces or extends a required task.

## Guard rails

- Never skips or extends a required task
- Approved maintenance programme and authority rule
- Human sign-off stays
- Model risk review before go-live (Tier 1)

## Connected flows

- [Engineering UC2: Spare parts demand forecasting](03-uc2-spare-parts-demand-forecasting.md)
- [Engineering UC3: Technical log and defect text mining](03-uc3-technical-log-and-defect-text-mining.md)
- [Engineering UC4: Engineer troubleshooting assistant (GenAI)](03-uc4-engineer-troubleshooting-assistant-genai.md)
- [Operations UC2: Disruption recovery optimisation](01-uc2-disruption-recovery-optimisation.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
