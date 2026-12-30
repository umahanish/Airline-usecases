# 04 · UC5 Waste measurement with computer vision

[Flows index](../README.md) · [Catering page](../../docs/04-catering.md#uc5-waste-measurement-with-computer-vision) · [Interactive explorer](../index.html#04-uc5)

> Photograph returned trolleys at the unloading line and count what came back uneaten by dish, giving use cases 1 and 2 the label they train on.

![End-to-end swimlane for Waste measurement with computer vision](../svg/04-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A returned trolley reaches the unloading line at the hub kitchen and is scanned by its trolley tag. |
| Who owns the decision | Catering quality manager |
| Who else acts | Unloading line operator: scans the trolley and places trays<br>Quality analyst: checks low-confidence images<br>Catering data scientist: uses the counts as training labels |
| Systems touched | Camera station at the unloading line, Catering management system, Data lakehouse |
| Technique | Image classification of trays and inserts by dish and fill level, joined to the trolley's load record. |
| Maturity, wave, risk | Emerging, Wave 3, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Trolley tagged**<br>T-6h to T-60m | *No model: rule, review or person* | Flight and leg<br>Dishes and quantity per trolley | What will come back uneaten |
| 2 | **Unloading line**<br>Arrival to T+24h | Dish and fill level per tray (0 to 100%) | Image of each tray or insert<br>Dish loaded in that position<br>Flight and cabin of the trolley | Leftovers for the whole flight |
| 3 | **Flight labels**<br>T+24h to T+48h | *No model: rule, review or person* | Loaded and left over per dish<br>Boarded per cabin | · |
| 4 | **Monthly audit**<br>T+1d to T+30d | *No model: rule, review or person* | Camera error by dish and lighting | · |

## Stage by stage

### 1. Trolley tagged (T-6h to T-60m)

- **Who and what:** Catering loader: link each trolley tag to flight and load.
- **Systems:** Catering management system.
- **Data in:** Final load per trolley; Trolley tag scans.
- **Model:** none at this step.
- **Decision gate:** Every trolley tagged? ✓ Dispatch to aircraft · ✗ Tag before dispatch
- **Writes back:** Catering system: trolley to flight link.

### 2. Unloading line (Arrival to T+24h)

- **Who and what:** Unloading line operator: photograph trays and score fill level.
- **Systems:** Camera station at the unloading line, Catering management system.
- **Data in:** Tray and insert images; Trolley tag scan.
- **Model:** predicts *Dish and fill level per tray (0 to 100%)* with image classifier, camera fixed on the line. Output: Dish, fill level and confidence per image.
- **Decision gate:** Image confidence above 0.9? ✓ Count automatically · ✗ Send to quality analyst
- **Writes back:** Catering system: leftover count per dish.

### 3. Flight labels (T+24h to T+48h)

- **Who and what:** Catering data scientist: join leftovers to loaded counts per flight.
- **Systems:** Data lakehouse, Catering management system.
- **Data in:** Leftover counts per trolley; Final load per flight; Final boarded count.
- **Model:** none at this step.
- **Decision gate:** Counts match trays loaded? ✓ Publish labels to 04-uc1, 04-uc2 · ✗ Hold flight, check tags
- **Writes back:** Data lakehouse: waste labels per flight and dish.

### 4. Monthly audit (T+1d to T+30d)

- **Who and what:** Quality analyst: hand-count a sample against the camera.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Hand counts on sampled trolleys; Camera counts for the same trolleys.
- **Model:** none at this step.
- **Decision gate:** Camera error under 5%? ✓ Keep model version · ✗ Relabel images, retrain
- **Writes back:** Model registry: accuracy by dish.

## Human in the loop and fallback

- **Human in the loop:** Quality analyst checks every low-confidence image and the monthly sample; nobody is scored on the images.
- **Fallback:** Manual sample counts on a few flights a day, weighted up to the route.

## KPIs that move

- **Flights with a waste label:** From 5% sampled to 90% (illustrative)
- **Camera count error:** Under 5% vs hand count (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Counts an eaten meal as waste: the forecast learns to cut meals and shortages rise.
- **False negative:** Counts a full tray as eaten: waste stays hidden and the forecast keeps over-loading.
- **Threshold rule:** Route low-confidence images to a person; bias errors toward 'eaten', since a false waste label drives shortages.

## Guard rails

- Camera framed on the tray, staff kept out of frame
- Images kept only as long as labelling needs

## Connected flows

- [Catering UC1: Meal quantity forecasting](04-uc1-meal-quantity-forecasting.md)
- [Catering UC2: Meal choice prediction](04-uc2-meal-choice-prediction.md)
- [Catering UC4: Kitchen production and procurement planning](04-uc4-kitchen-production-and-procurement-planning.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
