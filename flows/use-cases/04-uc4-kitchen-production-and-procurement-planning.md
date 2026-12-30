# 04 · UC4 Kitchen production and procurement planning

[Flows index](../README.md) · [Catering page](../../docs/04-catering.md#uc4-kitchen-production-and-procurement-planning) · [Interactive explorer](../index.html#04-uc4)

> Turn meal forecasts into ingredient orders and kitchen shift plans, so the kitchen buys what it will cook before it spoils, with every lot still traced.

![End-to-end swimlane for Kitchen production and procurement planning](../svg/04-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Daily planning run for each production day, using the meal forecasts of every flight departing that day. |
| Who owns the decision | Kitchen operations manager |
| Who else acts | Procurement planner: places ingredient orders with suppliers<br>Production planner: sequences cooking and packing shifts<br>Food safety officer: checks lot traceability and shelf life<br>Executive chef: confirms recipe yields |
| Systems touched | ERP (procurement and inventory), Kitchen production system, Catering management system |
| Technique | Forecast-driven purchase optimisation (meal forecast times recipes, inside lead time and shelf life), then shift scheduling. |
| Maturity, wave, risk | Proven, Wave 2, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Ingredient order**<br>T-14d to T-72h | Ingredient quantity needed per production day | Meals per dish forecast (P50, P80)<br>Recipe quantity per meal<br>Supplier lead time and pack size<br>Stock on hand by lot and expiry<br>Days to production | Final meal counts<br>Aircraft swaps<br>Late menu substitutions |
| 2 | **Production plan**<br>T-48h to T-12h | Meals per dish per shift, inside capacity | Meals per dish per departure wave<br>Lots received and expiry<br>Chiller and oven capacity<br>Staff hours available | Final load counts<br>Top-up requests |
| 3 | **Final adjustment**<br>T-6h to T-3h | *No model: rule, review or person* | Final load minus produced, per dish<br>Buffer stock by lot and expiry | Top-up shortfall at the gate |
| 4 | **Spoilage review**<br>T+1d to T+7d | *No model: rule, review or person* | Spoilage per item<br>Lots traced to flights | · |

## Stage by stage

### 1. Ingredient order (T-14d to T-72h)

- **Who and what:** Procurement planner: order ingredients for the production day.
- **Systems:** ERP (procurement and inventory), Catering management system.
- **Data in:** Meal forecasts from 04-uc1 and 04-uc2; Recipes and yields; Supplier lead times; Stock on hand and shelf life.
- **Model:** predicts *Ingredient quantity needed per production day* with forecast x recipes, purchase optimiser. Output: Order per item with expected spoilage.
- **Decision gate:** Order used within shelf life? ✓ Place purchase orders · ✗ Split order, later delivery
- **Writes back:** ERP: purchase orders per supplier.

### 2. Production plan (T-48h to T-12h)

- **Who and what:** Production planner: plan cooking and packing shifts.
- **Systems:** Kitchen production system, ERP (procurement and inventory).
- **Data in:** Meal counts at check-in open; Goods received with lot numbers; Chiller and oven capacity; Staff on shift.
- **Model:** predicts *Meals per dish per shift, inside capacity* with scheduling optimiser on forecast counts. Output: Shift plan with chiller and oven use.
- **Decision gate:** Plan fits shifts and chillers? ✓ Release production plan · ✗ Re-sequence or add a shift
- **Writes back:** Kitchen production system: shift plan; ERP: lots issued to production.

### 3. Final adjustment (T-6h to T-3h)

- **Who and what:** Production lead: close the gap to the final load counts.
- **Systems:** Kitchen production system, Catering management system.
- **Data in:** Final load counts from 04-uc1; Buffer stock in chillers.
- **Model:** none at this step.
- **Decision gate:** Gap inside buffer stock? ✓ Pick from buffer stock · ✗ Cook a top-up batch
- **Writes back:** Kitchen production system: top-up batch.

### 4. Spoilage review (T+1d to T+7d)

- **Who and what:** Food safety officer: write off expired stock, check lot trace.
- **Systems:** ERP (procurement and inventory), Data lakehouse.
- **Data in:** Write-offs by lot; Order vs used per item.
- **Model:** none at this step.
- **Decision gate:** Spoilage in band, lots traced? ✓ Keep order rules · ✗ Retune optimiser, fix trace
- **Writes back:** ERP: write-off by lot.

## Human in the loop and fallback

- **Human in the loop:** Procurement planner approves orders above a value limit; the food safety officer can block any lot, whatever the plan says.
- **Fallback:** Par-level ordering per item from last month's use, with the chef's manual production sheet.

## KPIs that move

- **Ingredient spoilage:** Down from 6% to 3.5% of spend (illustrative)
- **Cost of goods per meal:** Down 3% (illustrative)
- **Lots traced to flights:** 100%, a hard target (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Over-order: stock expires in the chiller and is written off.
- **False negative:** Under-order: a dish swap or rush buy at a premium, or a flight with the wrong menu.
- **Threshold rule:** Order to P80 for long-life items and P50 plus buffer for short-life ones; shelf life is a hard limit.

## Guard rails

- Food safety lot traceability must stay intact
- Shelf life and allergen separation are hard constraints

## Connected flows

- [Catering UC1: Meal quantity forecasting](04-uc1-meal-quantity-forecasting.md)
- [Catering UC2: Meal choice prediction](04-uc2-meal-choice-prediction.md)
- [Corporate UC3: Spend analytics and supplier risk](10-uc3-spend-analytics-and-supplier-risk.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
