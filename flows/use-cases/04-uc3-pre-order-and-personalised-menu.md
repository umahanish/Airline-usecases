# 04 · UC3 Pre-order and personalised menu

[Flows index](../README.md) · [Catering page](../../docs/04-catering.md#uc3-pre-order-and-personalised-menu) · [Interactive explorer](../index.html#04-uc3)

> Let premium passengers pre-order a main course, rank the menu from their own past choices where they consented, and serve the dish by seat.

![End-to-end swimlane for Pre-order and personalised menu](../svg/04-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A premium cabin booking enters the pre-order window (T-30d), and again when the pre-order reminder is due. |
| Who owns the decision | Premium cabin product manager |
| Who else acts | Product manager: owns menu offer and pre-order rules<br>Privacy officer: sets consent and retention for dietary data<br>Catering planner: feeds pre-orders into production<br>Cabin crew: serve the pre-ordered dish by seat |
| Systems touched | Digital channels (web, app), Customer data platform, Catering management system, Crew tablet app |
| Technique | Recommender on the passenger's own past choices (only with consent) plus a pre-order propensity model for one reminder. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 3: customer-facing |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Pre-order opens**<br>T-30d to T-72h | Dish this passenger picks from this menu | Route, cabin and departure time band<br>Dishes on this flight's menu<br>Own past choices (consented only)<br>Trip type and length<br>Loyalty tier | Whether they pre-order<br>Late menu substitutions<br>Aircraft swap |
| 2 | **Pre-order reminder**<br>T-72h to T-24h | Passenger completes a pre-order after a reminder | Pre-ordered or not<br>Past pre-order behaviour<br>Messages sent this trip<br>Opened earlier messages | Choice on board if no pre-order<br>Final boarded |
| 3 | **Pre-order cut-off**<br>T-24h | *No model: rule, review or person* | Pre-orders per dish<br>Dish availability | Seat changes before boarding<br>Upgrades into the cabin |
| 4 | **Onboard service**<br>Off-block to arrival | *No model: rule, review or person* | Seat of each pre-order<br>Pre-ordered dish loaded | · |
| 5 | **Learning loop**<br>T+1d to T+30d | *No model: rule, review or person* | Pre-order rate vs holdout<br>Misses per 1,000 pre-orders<br>Satisfaction score | · |

## Stage by stage

### 1. Pre-order opens (T-30d to T-72h)

- **Who and what:** Digital channel (automatic): rank menu dishes for this passenger.
- **Systems:** Digital channels (web, app), Customer data platform.
- **Data in:** Menu for the flight and cabin; Consent flags; Past dish choices (if consented).
- **Model:** predicts *Dish this passenger picks from this menu* with recommender on own past choices. Output: Ranked dishes with pick probability.
- **Decision gate:** Consent to use past choices? ✓ Show personalised order · ✗ Show menu in standard order
- **Writes back:** Digital channel: ranked menu shown; PSS: pre-order on the booking.

### 2. Pre-order reminder (T-72h to T-24h)

- **Who and what:** Digital channel (automatic): decide whether to send one reminder.
- **Systems:** Customer data platform, Messaging service.
- **Data in:** Pre-order status; Marketing and service consent; Messages already sent.
- **Model:** predicts *Passenger completes a pre-order after a reminder* with propensity model with uplift holdout. Output: Uplift in pre-order probability.
- **Decision gate:** Reminder lifts pre-order? ✓ Send one reminder · ✗ No message, avoid fatigue
- **Writes back:** Messaging service: reminder sent.

### 3. Pre-order cut-off (T-24h)

- **Who and what:** Catering planner: lock pre-orders into production.
- **Systems:** Catering management system, Kitchen production system.
- **Data in:** Pre-orders by seat; Dish stock and production plan.
- **Model:** none at this step.
- **Decision gate:** Pre-ordered dish available? ✓ Confirm dish to passenger · ✗ Offer alternative, apologise
- **Writes back:** Catering system: pre-ordered meals by seat.

### 4. Onboard service (Off-block to arrival)

- **Who and what:** Cabin crew: serve the pre-ordered dish by seat.
- **Systems:** Crew tablet app.
- **Data in:** Final seat map; Pre-orders by seat.
- **Model:** none at this step.
- **Decision gate:** Pre-order served? ✓ Log served · ✗ Log miss, start recovery
- **Writes back:** Crew app: served or missed per seat.

### 5. Learning loop (T+1d to T+30d)

- **Who and what:** Data scientist: measure uplift and purge expired data.
- **Systems:** Data lakehouse, Customer data platform.
- **Data in:** Pre-orders and served log; Holdout group results; Satisfaction survey.
- **Model:** none at this step.
- **Decision gate:** Uplift over holdout? ✓ Keep recommender · ✗ Roll back to standard order
- **Writes back:** Customer data platform: choices past retention deleted.

## Human in the loop and fallback

- **Human in the loop:** Product manager approves the menu and rules; a missed pre-order goes to crew and service recovery, never left to the model.
- **Fallback:** Menu shown in standard order; pre-order still works without any ranking.

## KPIs that move

- **Pre-order rate, premium cabins:** 35% of passengers (illustrative)
- **Pre-orders missed:** Under 5 per 1,000 (illustrative)
- **Meal satisfaction score:** +0.3 on a 5-point scale (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Recommend a dish the passenger dislikes, or one that hints at their faith or health: trust lost.
- **False negative:** Best dish not shown first: small loss, they pick from the full menu anyway.
- **Threshold rule:** Rank only on consented past choices; never infer diet, religion or health, and fall back to standard order when unsure.

## Guard rails

- Dietary choices are sensitive under PDPPL and GDPR: consent first
- Minimal retention of past choices
- Special meals stay rule-based

## Connected flows

- [Catering UC2: Meal choice prediction](04-uc2-meal-choice-prediction.md)
- [Digital UC1: Personalised search and offer ranking](11-uc1-personalised-search-and-offer-ranking.md)
- [Loyalty UC2: Next best offer for earn and burn](12-uc2-next-best-offer-for-earn-and-burn.md)
- [Loyalty UC5: Service recovery after disruption](12-uc5-service-recovery-after-disruption.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
