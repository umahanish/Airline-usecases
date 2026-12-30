# 06 · UC5 ULD build-up optimisation

[Flows index](../README.md) · [Cargo page](../../docs/06-cargo.md#uc5-uld-build-up-optimisation) · [Interactive explorer](../index.html#06-uc5)

> Pack accepted pieces into pallets and containers (ULDs) to use more volume, inside weight limits, contours and special cargo rules.

![End-to-end swimlane for ULD build-up optimisation](../svg/06-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Booked shipments for a flight reach the build-up planning cut-off, then accepted pieces are measured at the warehouse. |
| Who owns the decision | Warehouse build-up supervisor |
| Who else acts | Build-up planner: requests ULDs and plans the packing<br>Build-up team: packs pieces to the instructions<br>Load controller: places ULDs and signs the load sheet<br>Warehouse supervisor: approves any change to the plan |
| Systems touched | Warehouse system, ULD control system, Load control system, Cargo management system |
| Technique | 3D bin-packing optimisation with weight, contour, floor loading and segregation constraints; constraints come from the aircraft limits, not the model. |
| Maturity, wave, risk | Emerging, Wave 3, Tier 1: flight safety, human always decides |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Pre-plan**<br>T-24h to T-8h | ULD types and count needed for the flight | Declared piece sizes and weights<br>Expected tendered shipments<br>Aircraft type and hold positions<br>ULD types and contours<br>Special cargo codes | Measured piece sizes<br>Shipments that do not tender<br>Final payload limit |
| 2 | **Build-up**<br>T-8h to T-4h | Piece placement per ULD inside all limits | Measured piece sizes and weights<br>Stackable or not, this way up<br>DG and segregation codes<br>ULD weight limit and contour | Final ULD scale weight<br>Late shipments |
| 3 | **Weigh and check**<br>T-4h to T-2h | *No model: rule, review or person* | Actual ULD gross weight<br>Contour passed or not | Hold position |
| 4 | **Load plan**<br>T-2h to T-45m | *No model: rule, review or person* | Actual ULD weights<br>Centre of gravity limits<br>DG positions | · |
| 5 | **Volume review**<br>T+1d to T+30d | *No model: rule, review or person* | Volume use per ULD<br>Rebuild count<br>Handling time per ULD | · |

## Stage by stage

### 1. Pre-plan (T-24h to T-8h)

- **Who and what:** Build-up planner: plan ULDs from booked dimensions.
- **Systems:** Cargo management system, ULD control system.
- **Data in:** Booked pieces, sizes and weights; Show-up forecast from 06-uc1; ULD stock by type.
- **Model:** predicts *ULD types and count needed for the flight* with 3D bin packing on declared pieces. Output: ULDs needed and volume use, for example 78%.
- **Decision gate:** ULDs fit the hold positions? ✓ Reserve ULDs · ✗ Change mix, request ULDs
- **Writes back:** ULD control system: ULDs reserved per flight.

### 2. Build-up (T-8h to T-4h)

- **Who and what:** Build-up team: pack pieces to the optimised plan.
- **Systems:** Warehouse system.
- **Data in:** Measured sizes and weights at acceptance; Accepted DG list from 06-uc4; ULD limits.
- **Model:** predicts *Piece placement per ULD inside all limits* with 3D packing with weight and balance limits. Output: Build plan per ULD with gross weight.
- **Decision gate:** Each ULD under its limits? ✓ Release build instructions · ✗ Re-pack or split the ULD
- **Writes back:** Warehouse system: build instructions per ULD.

### 3. Weigh and check (T-4h to T-2h)

- **Who and what:** Warehouse supervisor: weigh each built ULD on a certified scale.
- **Systems:** Warehouse system, Load control system.
- **Data in:** Scale weight per ULD; Contour check.
- **Model:** none at this step.
- **Decision gate:** Scale weight matches plan? ✓ Send weights to load control · ✗ Rebuild and re-weigh
- **Writes back:** Load control: actual ULD weights.

### 4. Load plan (T-2h to T-45m)

- **Who and what:** Load controller: place ULDs inside the balance envelope.
- **Systems:** Load control system.
- **Data in:** ULD weights; Passenger and bag figures; Fuel figure.
- **Model:** none at this step.
- **Decision gate:** Centre of gravity in limits? ✓ Sign the load sheet · ✗ Move or offload a ULD
- **Writes back:** Load control: signed load sheet.

### 5. Volume review (T+1d to T+30d)

- **Who and what:** Cargo data scientist: compare planned and built volume use.
- **Systems:** Data lakehouse.
- **Data in:** Built vs planned per ULD; Rebuilds and their cause.
- **Model:** none at this step.
- **Decision gate:** Volume use above target? ✓ Keep packing rules · ✗ Tune packing rules
- **Writes back:** Warehouse system: packing rule version.

## Human in the loop and fallback

- **Human in the loop:** The build-up team can reject any instruction that looks unsafe; the load controller alone signs the load sheet.
- **Fallback:** Build-up by experienced staff to standard rules, with the same weighing and load control checks.

## KPIs that move

- **Volume use per ULD:** From 70% to 78% (illustrative)
- **Revenue per flight:** +2% from extra pieces carried (illustrative)
- **ULD rebuilds:** Under 2% of ULDs (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Plan packs a ULD that fails weight or contour: rebuild, delay and possible offload.
- **False negative:** Plan leaves space unused: fewer pieces carried, revenue left in the warehouse.
- **Threshold rule:** Treat weight, contour and segregation as hard limits with a margin; only volume use is optimised.

## Guard rails

- Load limits and centre of gravity are safety constraints
- Every ULD weighed on a certified scale
- DG segregation rules are hard constraints

## Connected flows

- [Cargo UC1: Cargo capacity and demand forecasting](06-uc1-cargo-capacity-and-demand-forecasting.md)
- [Cargo UC4: Dangerous goods and special cargo checks](06-uc4-dangerous-goods-and-special-cargo-checks.md)
- [Ground UC5: Load control and weight-and-balance assistant](02-uc5-load-control-and-weight-and-balance-assistant.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
