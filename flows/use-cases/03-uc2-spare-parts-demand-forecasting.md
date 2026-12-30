# 03 · UC2 Spare parts demand forecasting

[Flows index](../README.md) · [Engineering page](../../docs/03-engineering-mro.md#uc2-spare-parts-demand-forecasting) · [Interactive explorer](../index.html#03-uc2)

> Forecast rare, lumpy part demand per station, linked to maintenance alerts, so the part is where the aircraft is without tying up cash in stock.

![End-to-end swimlane for Spare parts demand forecasting](../svg/03-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Annual stock plan, monthly replenishment run and every predictive maintenance alert that names a part. |
| Who owns the decision | Materials planning manager |
| Who else acts | Materials planner: sets stock levels and orders<br>Stores controller: moves parts between stations<br>Reliability engineer: shares removal forecasts<br>Procurement: manages pooling and supplier contracts |
| Systems touched | ERP stores, MIS (maintenance information system), Supplier and pool portal |
| Technique | Intermittent-demand forecasting (Croston-style or ML) per part and station, fed by removal forecasts from the maintenance alerts. |
| Maturity, wave, risk | Proven, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Annual stock plan**<br>Next 12 months | Demand per part and station, next 12 months | Demand history and zero periods<br>Fleet hours and cycles planned<br>Planned checks by station<br>Removal rate per part | Actual failures<br>Supplier delays |
| 2 | **Replenishment**<br>Supplier lead time | Demand inside the supplier lead time | Stock on hand and on order<br>Lead time and its spread<br>Parts named in open alerts<br>Parts away for repair | Failures inside the lead time |
| 3 | **Alert-driven move**<br>Next 10 days | Part needed at this station in 10 days | Alert risk and component<br>Where the tail night-stops next<br>Part on hand per station | Whether the part fails |
| 4 | **AOG event**<br>Same day | *No model: rule, review or person* | Part, station and aircraft<br>Stock anywhere in the network | · |
| 5 | **Quarterly review**<br>Every quarter | *No model: rule, review or person* | Error by demand class<br>Stock-outs on rare parts | · |

## Stage by stage

### 1. Annual stock plan (Next 12 months)

- **Who and what:** Materials planner: forecast demand per part and station.
- **Systems:** ERP stores, MIS (maintenance information system).
- **Data in:** Part consumption history; Fleet and check plan; Removal rates per part.
- **Model:** predicts *Demand per part and station, next 12 months* with croston-style intermittent forecast. Output: Demand distribution and fill-rate per stock level.
- **Decision gate:** Fill-rate target met? ✓ Keep stock levels · ✗ Raise minimum or join a pool
- **Writes back:** ERP stores: minimum and maximum stock.

### 2. Replenishment (Supplier lead time)

- **Who and what:** Materials planner: monthly order run.
- **Systems:** ERP stores, Supplier and pool portal.
- **Data in:** Stock on hand and on order; Supplier lead times; Open maintenance alerts.
- **Model:** predicts *Demand inside the supplier lead time* with lead-time demand forecast. Output: Stock-out risk per part.
- **Decision gate:** Stock-out risk in lead time? ✓ Raise an order now · ✗ No order this run
- **Writes back:** ERP stores: purchase requisition.

### 3. Alert-driven move (Next 10 days)

- **Who and what:** Stores controller: place the part for a predicted removal.
- **Systems:** ERP stores, MIS (maintenance information system).
- **Data in:** Predictive maintenance alerts; Tail schedule by station; Stock by station.
- **Model:** predicts *Part needed at this station in 10 days* with alert risk times tail schedule. Output: Need probability per part and station.
- **Decision gate:** Part at the right station? ✓ Reserve it on the work order · ✗ Move part or borrow from pool
- **Writes back:** ERP stores: stock transfer; MIS: part reservation on work order.

### 4. AOG event (Same day)

- **Who and what:** Stores controller: unplanned part need, aircraft on ground.
- **Systems:** ERP stores, Supplier and pool portal.
- **Data in:** AOG request from line maintenance.
- **Model:** none at this step.
- **Decision gate:** Part in stock at the station? ✓ Issue the part · ✗ AOG order from pool or supplier
- **Writes back:** ERP stores: AOG order; MIS: part ETA on work order.

### 5. Quarterly review (Every quarter)

- **Who and what:** Materials planner: accuracy and rare-part bias review.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Actual demand; AOG events caused by parts; Stock value.
- **Model:** none at this step.
- **Decision gate:** Fill-rate and bias in band? ✓ Keep model version · ✗ Retrain, review rare parts
- **Writes back:** Model registry: accuracy by demand class.

## Human in the loop and fallback

- **Human in the loop:** Planners approve stock levels and orders; parts that are no-go items for dispatch get a minimum set by engineering, not the model.
- **Fallback:** Fixed minimum and maximum stock from last year's consumption and pooling contracts.

## KPIs that move

- **Fill rate:** 97% at the hub (illustrative)
- **Inventory value:** -8% (illustrative)
- **AOG hours caused by parts:** -25% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Over-forecast: cash tied up in parts that sit on the shelf and may expire or become obsolete.
- **False negative:** Under-forecast: part missing, aircraft on ground, AOG freight and delay costs.
- **Threshold rule:** Stock no-go items to a high fill rate whatever the forecast says; for the rest, trade holding cost against AOG cost.

## Guard rails

- Rare parts reviewed by a person
- Only approved parts with traceable certificates

## Connected flows

- [Engineering UC1: Predictive maintenance on aircraft systems](03-uc1-predictive-maintenance-on-aircraft-systems.md)
- [Corporate UC3: Spend analytics and supplier risk](10-uc3-spend-analytics-and-supplier-risk.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
