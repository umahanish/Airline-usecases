# 02 · UC1 Turnaround monitoring with computer vision

[Flows index](../README.md) · [Ground page](../../docs/02-ground-services.md#uc1-turnaround-monitoring-with-computer-vision) · [Interactive explorer](../index.html#02-uc1)

> Apron cameras detect each turnaround task as it starts and ends, so the late task is seen and fixed before the door closes late.

![End-to-end swimlane for Turnaround monitoring with computer vision](../svg/02-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Aircraft on approach to a camera-equipped stand at the hub; the event feed runs until pushback. |
| Who owns the decision | Ramp lead (turnaround coordinator) for the stand |
| Who else acts | Ramp lead: acts on the late task alert<br>Hub control: updates target off-block and the slot<br>Airport operator: owns the cameras and the event feed<br>Privacy officer: checks blurring and purpose limits |
| Systems touched | Stand camera event feed, AODB, Ground handling dispatch system |
| Technique | Computer vision on apron cameras detects turnaround events, then a short-horizon model predicts off-block delay from the tasks still open. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Turn plan**<br>T-120m to T-90m | *No model: rule, review or person* | Aircraft type and turn time<br>Inbound estimated on-block<br>Teams and vehicles assigned<br>Stand allocated | Actual on-block<br>Task start and end times<br>Late vehicles |
| 2 | **On stand**<br>T-75m to T-45m | Start and end time of each task (fuel, catering, bags) | Image of the stand now<br>Objects seen (truck, belt loader, stairs)<br>Task planned start times | Tasks not started yet<br>Door closure time |
| 3 | **Close-out**<br>T-45m to T-15m | Off-block delay from open tasks (minutes) | Tasks done and still open<br>Minutes late per open task<br>Passengers boarded vs checked in<br>Bags loaded vs accepted | Actual door closure<br>Actual off-block |
| 4 | **Pushback**<br>T-15m to off-block | Vehicle or person in the stand danger zone | Vehicles and equipment on stand<br>Doors and holds closed<br>Tug connected | Actual taxi-out |
| 5 | **Per-stand monitoring**<br>T+24h to T+30d | *No model: rule, review or person* | Recall and precision per stand and event<br>Light, weather and camera angle | · |

## Stage by stage

### 1. Turn plan (T-120m to T-90m)

- **Who and what:** Ramp lead: build the task plan for the turn.
- **Systems:** AODB, Ground handling dispatch system.
- **Data in:** Inbound estimated on-block; Task standards per aircraft type; Stand and team assignment.
- **Model:** none at this step.
- **Decision gate:** Stand and teams in place? ✓ Publish the turn plan · ✗ Re-assign stand or team
- **Writes back:** Ground handling dispatch system: task plan per team.

### 2. On stand (T-75m to T-45m)

- **Who and what:** Stand camera model (automatic): detect task events on the stand.
- **Systems:** Stand camera event feed, AODB.
- **Data in:** Camera snapshots every few seconds; Turn plan with target times.
- **Model:** predicts *Start and end time of each task (fuel, catering, bags)* with object detection plus event rules. Output: Event with time and confidence, for example 0.93.
- **Decision gate:** Every task started on time? ✓ Keep the plan · ✗ Alert the late task's team
- **Writes back:** AODB: actual task times; Ground handling dispatch system: late task alert.

### 3. Close-out (T-45m to T-15m)

- **Who and what:** Hub control: predict off-block from tasks still open.
- **Systems:** AODB, DCS.
- **Data in:** Task events so far; Boarding progress; Bag load progress.
- **Model:** predicts *Off-block delay from open tasks (minutes)* with gradient-boosted regressor on task events. Output: Predicted off-block with P80.
- **Decision gate:** Predicted off-block on time? ✓ Confirm target off-block · ✗ Escalate, update target off-block
- **Writes back:** AODB: target off-block time; Event stream: turn running late.

### 4. Pushback (T-15m to off-block)

- **Who and what:** Ramp lead: check stand clear before pushback.
- **Systems:** Stand camera event feed, Ground handling dispatch system.
- **Data in:** Camera snapshots; Vehicle positions on stand.
- **Model:** predicts *Vehicle or person in the stand danger zone* with object detection, faces blurred. Output: Zone clear or blocked, with image.
- **Decision gate:** Camera says stand is clear? ✓ Ramp lead does visual check · ✗ Hold, ramp lead clears stand
- **Writes back:** Ground handling dispatch system: stand safety event.

### 5. Per-stand monitoring (T+24h to T+30d)

- **Who and what:** Computer vision engineer: recall per stand against manual audit.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Sampled images labelled by auditors; Detected vs actual task times.
- **Model:** none at this step.
- **Decision gate:** Recall per stand inside band? ✓ Keep model version · ✗ Relabel stand, retrain
- **Writes back:** Model registry: metrics per stand.

## Human in the loop and fallback

- **Human in the loop:** The ramp lead acts on every alert and always does the pushback safety check; the camera only points to the late task or a possible hazard.
- **Fallback:** Manual turn reporting by the ramp lead on the handheld and standard ground handling milestones.

## KPIs that move

- **Turnaround time:** -3 minutes on wide-body turns (illustrative)
- **Departures delayed by ground:** -12% (illustrative)
- **Event recall per stand:** 92% for fuel truck arrival (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** False late alert: a team is chased for a task already running, and alerts lose trust.
- **False negative:** Late task missed: door closes late, slot lost, knock-on delay through the day.
- **Threshold rule:** Alert on predicted delay, not one missed frame; the safety zone check never replaces the ramp lead's visual check.

## Guard rails

- Blur faces, state the purpose
- Never score individual staff (would be Tier 2)
- Monitor drift per stand

## Connected flows

- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)
- [Ground UC2: Ground staff and equipment rostering](02-uc2-ground-staff-and-equipment-rostering.md)
- [Ground UC5: Load control and weight-and-balance assistant](02-uc5-load-control-and-weight-and-balance-assistant.md)
- [Corporate UC1: Safety report analytics](10-uc1-safety-report-analytics.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
