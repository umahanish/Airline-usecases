# 05 · UC4 Ancillary offer and bundle personalisation

[Flows index](../README.md) · [Commercial page](../../docs/05-commercial.md#uc4-ancillary-offer-and-bundle-personalisation) · [Interactive explorer](../index.html#05-uc4)

> Pick which seat, bag, lounge or upgrade offer to show at each touchpoint, and learn from what is taken.

![End-to-end swimlane for Ancillary offer and bundle personalisation](../svg/05-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A passenger reaches an offer touchpoint: booking path, manage booking, check-in or pre-departure email. |
| Who owns the decision | Ancillary revenue manager |
| Who else acts | Ancillary revenue manager: sets offer catalogue and guardrails<br>Privacy officer: checks consent rules<br>Marketing: owns the message and channel |
| Systems touched | Merchandising platform, PSS reservations, Customer data platform |
| Technique | Propensity models plus a contextual bandit that chooses which offer to show. |
| Maturity, wave, risk | Proven, Wave 1, Tier 3: customer-facing |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Booking path**<br>T-330d to T-7d | Offer accepted at this touchpoint | Trip type and length<br>Party size and children<br>Fare family chosen<br>Loyalty tier<br>Past purchases (if consented) | Seat map fill at departure<br>Bags actually carried |
| 2 | **Check-in**<br>T-24h to T-3h | Paid upgrade or bag accepted | Seats left in upper cabin<br>Bags declared vs allowance<br>Earlier offers declined | Gate upgrades for operational reasons |
| 3 | **Learning loop**<br>Every week | *No model: rule, review or person* | Attach rate by offer<br>Margin per passenger | · |

## Stage by stage

### 1. Booking path (T-330d to T-7d)

- **Who and what:** Merchandising platform: choose bundle and seat offer at booking.
- **Systems:** Merchandising platform, Offer engine.
- **Data in:** Booking context; Loyalty tier; Consent flags.
- **Model:** predicts *Offer accepted at this touchpoint* with contextual bandit. Output: Ranked offers with expected margin.
- **Decision gate:** Consent and margin rules met? ✓ Show top-ranked offer · ✗ Show default offer
- **Writes back:** PSS: purchased ancillaries (EMD); Offer log: shown and taken.

### 2. Check-in (T-24h to T-3h)

- **Who and what:** Merchandising platform: upgrade and extra-bag offer at check-in.
- **Systems:** DCS, Merchandising platform.
- **Data in:** Cabin load; Upgrade list; Bags declared.
- **Model:** predicts *Paid upgrade or bag accepted* with propensity model. Output: Offer price and probability.
- **Decision gate:** Upper cabin seats free? ✓ Offer paid upgrade · ✗ Offer seat or bag only
- **Writes back:** DCS: upgrade inventory used.

### 3. Learning loop (Every week)

- **Who and what:** Data scientist: measure uplift against holdout.
- **Systems:** Data lakehouse.
- **Data in:** Offers shown and taken; Holdout group results.
- **Model:** none at this step.
- **Decision gate:** Uplift over holdout? ✓ Keep policy · ✗ Reset bandit, review offers
- **Writes back:** Merchandising platform: offer policy.

## Human in the loop and fallback

- **Human in the loop:** Ancillary manager approves the offer catalogue and price ranges; the bandit only chooses among approved offers.
- **Fallback:** Static offer order per touchpoint.

## KPIs that move

- **Ancillary revenue per pax:** +6% vs holdout (illustrative)
- **Attach rate:** 22% seats, 9% bags (illustrative)

## Cost of a wrong decision

**Both errors cost about the same.**

- **False positive:** Offer shown that annoys: lower conversion of the main fare, offer fatigue.
- **False negative:** Best offer not shown: lost margin.
- **Threshold rule:** Cap offers per journey; never let an ancillary offer block booking completion.

## Guard rails

- Consent for personalisation, EU passengers above all
- Same price for the same offer context

## Connected flows

- [Digital UC1: Personalised search and offer ranking](11-uc1-personalised-search-and-offer-ranking.md)
- [Loyalty UC2: Next best offer for earn and burn](12-uc2-next-best-offer-for-earn-and-burn.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
