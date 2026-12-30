# 03 · UC5 Visual inspection (drones and borescope images)

[Flows index](../README.md) · [Engineering page](../../docs/03-engineering-mro.md#uc5-visual-inspection-drones-and-borescope-images) · [Interactive explorer](../index.html#03-uc5)

> Computer vision finds dents, lightning strike marks and blade damage in drone and borescope images and ranks them for the engineer, who still decides.

![End-to-end swimlane for Visual inspection (drones and borescope images)](../svg/03-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A lightning or bird strike report, a planned check, or a borescope inspection due by interval. |
| Who owns the decision | Certifying engineer for the inspection |
| Who else acts | Certifying engineer: assesses every finding, signs off<br>Drone operator: flies the scan in the hangar<br>Engine shop engineer: reviews borescope trends<br>Quality manager: owns approval to use the tool |
| Systems touched | Drone and borescope image store, MIS (maintenance information system), Structural repair records |
| Technique | Computer vision detection and segmentation of damage, plus trend models of blade damage growth between borescope looks. |
| Maturity, wave, risk | Experimental, Wave 3, Tier 1: flight safety, human always decides |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Inspection trigger**<br>On event or interval | *No model: rule, review or person* | Reason for inspection<br>Aircraft area to inspect<br>Tool approved for this task | Damage found<br>Damage size |
| 2 | **Scan and detect**<br>During ground time | Damage location and type per image | Image and position on aircraft<br>Paint scheme and light<br>Known repairs on this tail | Engineer's measurement<br>Within manual limits or not |
| 3 | **Engineer assessment**<br>Same ground time | *No model: rule, review or person* | Measured size of each finding<br>Allowable limits<br>Previous repairs nearby | Repair time if needed |
| 4 | **Borescope trend**<br>To next inspection | Damage reaches limit before next inspection | Damage size at each past look<br>Cycles since last look<br>Hot, sandy operating share | Damage at the next look |
| 5 | **Learning loop**<br>Every quarter | *No model: rule, review or person* | Recall by damage type<br>Misses on new paint or light | · |

## Stage by stage

### 1. Inspection trigger (On event or interval)

- **Who and what:** Maintenance control: decide drone, borescope or manual check.
- **Systems:** MIS (maintenance information system).
- **Data in:** Strike report or task due; Approved methods for the task.
- **Model:** none at this step.
- **Decision gate:** Drone approved for this task? ✓ Book drone scan · ✗ Manual inspection only
- **Writes back:** MIS: inspection work order and method.

### 2. Scan and detect (During ground time)

- **Who and what:** Drone operator: capture images, detect damage.
- **Systems:** Drone and borescope image store.
- **Data in:** Drone or borescope images; Aircraft surface map.
- **Model:** predicts *Damage location and type per image* with detection and segmentation model. Output: Findings ranked by size and confidence.
- **Decision gate:** Any finding above threshold? ✓ Rank findings for engineer · ✗ Engineer still reviews all images
- **Writes back:** Image store: findings with positions.

### 3. Engineer assessment (Same ground time)

- **Who and what:** Certifying engineer: measure and judge against manual limits.
- **Systems:** MIS (maintenance information system), Structural repair records.
- **Data in:** Ranked findings; Repair manual limits.
- **Model:** none at this step.
- **Decision gate:** Damage within manual limits? ✓ Sign off, release · ✗ Raise a repair work order
- **Writes back:** MIS: signed inspection and findings; Structural repair records: damage entry.

### 4. Borescope trend (To next inspection)

- **Who and what:** Engine shop engineer: predict blade damage growth.
- **Systems:** Drone and borescope image store, MIS (maintenance information system).
- **Data in:** Past borescope findings per blade; Engine cycles and temperatures.
- **Model:** predicts *Damage reaches limit before next inspection* with growth model on measured findings. Output: Cycles to limit with P10.
- **Decision gate:** Limit before next look? ✓ Ask to shorten interval · ✗ Keep the interval
- **Writes back:** MIS: interval change request (engineering); Engine shop plan: removal forecast.

### 5. Learning loop (Every quarter)

- **Who and what:** Computer vision engineer: recall vs engineer findings, retrain.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Engineer-labelled findings; Findings the model missed.
- **Model:** none at this step.
- **Decision gate:** Recall inside approved band? ✓ Keep model version · ✗ Retrain, re-approve
- **Writes back:** Model registry: recall by damage type.

## Human in the loop and fallback

- **Human in the loop:** The certifying engineer assesses every finding and every image area the task requires; the model only ranks where to look first.
- **Fallback:** Manual visual and borescope inspection per the approved task, as today.

## KPIs that move

- **Inspection time:** From 4 hours to 1 hour (illustrative)
- **Finding rate vs manual:** Equal or better on audit (illustrative)
- **Unplanned engine removals:** -10% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** False finding: engineer measures a mark that is dirt or paint, a few minutes lost.
- **False negative:** Missed damage: a dent or crack flies on, a possible structural or engine safety risk.
- **Threshold rule:** Set a low detection threshold and rank, never hide; the model never replaces the required inspection or sign-off.

## Guard rails

- Needs approval for use in a maintenance process
- Human sign-off stays
- Engineer reviews the whole required area
- Monitor drift on new liveries and light

## Connected flows

- [Engineering UC1: Predictive maintenance on aircraft systems](03-uc1-predictive-maintenance-on-aircraft-systems.md)
- [Engineering UC3: Technical log and defect text mining](03-uc3-technical-log-and-defect-text-mining.md)
- [Ground UC1: Turnaround monitoring with computer vision](02-uc1-turnaround-monitoring-with-computer-vision.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
