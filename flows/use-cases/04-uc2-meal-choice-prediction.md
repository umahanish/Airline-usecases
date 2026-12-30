# 04 · UC2 Meal choice prediction

[Flows index](../README.md) · [Catering page](../../docs/04-catering.md#uc2-meal-choice-prediction) · [Interactive explorer](../index.html#04-uc2)

> Predict the share of each main course per flight and cabin so the last row still gets a choice and the unpopular dish is not over-loaded.

![End-to-end swimlane for Meal choice prediction](../svg/04-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A new menu cycle is planned, then every flight's production plan and final load sets its dish split. |
| Who owns the decision | Menu and catering planning manager |
| Who else acts | Menu planner: sets dishes per route and cycle<br>Catering planner: applies the dish split per flight<br>Executive chef: confirms dishes can be produced at the ratio<br>Cabin crew: log the row where a dish ran out |
| Systems touched | Catering management system, Kitchen production system, Crew tablet app |
| Technique | Demand-share model by route, time of day, cabin and aggregate passenger mix, with a minimum buffer per dish. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Menu cycle set**<br>T-90d to T-30d | Share of each main course chosen, per route and cabin | Dish type and main protein<br>Route and departure time band<br>Cabin<br>Share of similar dishes last cycle<br>Season | Passenger mix on each flight<br>Pre-orders<br>Final boarded count |
| 2 | **Production plan**<br>T-72h to T-24h | Dish share on this flight, per cabin | Meal count estimate<br>Pre-orders received per dish<br>Point-of-sale mix (aggregate)<br>Departure time band<br>Dish shares from stage 1 | Who boards<br>Choices made on board<br>Final count |
| 3 | **Final load**<br>T-6h to T-3h | Meals per dish so each dish lasts to the last row | Final meal count per cabin<br>Pre-orders confirmed<br>Checked-in mix (aggregate only)<br>Dish split from stage 2 | Choices on board<br>Gate no-shows |
| 4 | **After the flight**<br>T+7h to T+48h | *No model: rule, review or person* | Row where each dish ran out<br>Leftovers per dish<br>Actual share chosen | · |

## Stage by stage

### 1. Menu cycle set (T-90d to T-30d)

- **Who and what:** Menu planner: set loading ratios for the new menu.
- **Systems:** Catering management system.
- **Data in:** Past consumption and leftovers by dish; New menu cycle; Route and time-of-day mix.
- **Model:** predicts *Share of each main course chosen, per route and cabin* with multinomial share model on past cycles. Output: Share per dish, for example 55/45 (illustrative).
- **Decision gate:** Shares fit the menu rules? ✓ Approve loading ratios · ✗ Chef adjusts menu or ratio
- **Writes back:** Catering system: dish loading ratio per route.

### 2. Production plan (T-72h to T-24h)

- **Who and what:** Catering planner: set dish split for the kitchen run.
- **Systems:** Catering management system, Kitchen production system.
- **Data in:** Meal count from 04-uc1; Pre-orders so far (04-uc3); Aggregate booking mix by point of sale.
- **Model:** predicts *Dish share on this flight, per cabin* with share model with flight-level mix features. Output: Meals per dish with P80 per dish.
- **Decision gate:** Split inside kitchen tolerance? ✓ Produce at forecast split · ✗ Use route standard split
- **Writes back:** Kitchen production system: meals per dish per flight.

### 3. Final load (T-6h to T-3h)

- **Who and what:** Catering planner: fix dish split on the trolleys.
- **Systems:** Catering management system.
- **Data in:** Final meal count from 04-uc1; Confirmed pre-orders; Checked-in cabin mix (aggregate).
- **Model:** predicts *Meals per dish so each dish lasts to the last row* with share model plus minimum buffer per dish. Output: Dish split, for example 150/124 economy.
- **Decision gate:** Each dish has its buffer? ✓ Load forecast split · ✗ Add buffer to the scarce dish
- **Writes back:** Catering system: dish split in final load.

### 4. After the flight (T+7h to T+48h)

- **Who and what:** Catering data scientist: join run-out rows and leftovers per dish.
- **Systems:** Crew tablet app, Data lakehouse.
- **Data in:** Crew run-out log (row and dish); Leftovers per dish from 04-uc5.
- **Model:** none at this step.
- **Decision gate:** Choice lasted to last row? ✓ Keep model version · ✗ Retrain shares for the route
- **Writes back:** Model registry: share error by route and dish.

## Human in the loop and fallback

- **Human in the loop:** Menu planner and chef approve ratios per cycle; the catering planner can force the route standard split on any flight.
- **Fallback:** Route standard split (for example 50/50) with a fixed buffer per dish.

## KPIs that move

- **Flights with no choice left:** Down from 9% to 4% (illustrative)
- **Waste per dish:** Unpopular dish leftovers down 25% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Over-load a dish: extra trays of it binned, while the total stays right.
- **False negative:** Under-load a dish: it runs out by row 30, the passengers behind get no choice and complain.
- **Threshold rule:** Keep a minimum buffer for each dish in each cabin, sized to its P80 share, before splitting the rest.

## Guard rails

- Passenger mix only as route-level aggregates, never per person
- Special meals outside the model

## Connected flows

- [Catering UC1: Meal quantity forecasting](04-uc1-meal-quantity-forecasting.md)
- [Catering UC3: Pre-order and personalised menu](04-uc3-pre-order-and-personalised-menu.md)
- [Catering UC5: Waste measurement with computer vision](04-uc5-waste-measurement-with-computer-vision.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
