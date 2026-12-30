# 05 · UC2 Continuous and dynamic pricing

[Flows index](../README.md) · [Commercial page](../../docs/05-commercial.md#uc2-continuous-and-dynamic-pricing) · [Interactive explorer](../index.html#05-uc2)

> Price each request between fare steps from willingness-to-pay instead of a fixed ladder of fare classes.

![End-to-end swimlane for Continuous and dynamic pricing](../svg/05-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A shopping request reaches the offer engine (direct or NDC channel). |
| Who owns the decision | Pricing manager |
| Who else acts | Pricing manager: sets price rules, floors and ceilings<br>Revenue analyst: watches yield and conversion by market<br>Compliance officer: reviews personalisation rules |
| Systems touched | Offer engine, RM system, Booking channels (web, app, NDC) |
| Technique | Willingness-to-pay model plus price optimisation inside rule-based floors and ceilings. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 3: customer-facing |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Price rules set**<br>Season, T-330d | *No model: rule, review or person* | Fare families and conditions<br>Market floor and ceiling | Live demand<br>Competitor moves |
| 2 | **Shopping request**<br>T-330d to T-1d | Probability of booking at each price point | Days to departure<br>Trip length and Saturday stay<br>Channel and point of sale<br>Bid price for the leg<br>Competitor lowest fare | Whether this shopper books<br>Shopper identity (unless signed in and consented) |
| 3 | **Daily review**<br>Every day | *No model: rule, review or person* | Conversion by price band<br>Yield vs control group | Final flight revenue |

## Stage by stage

### 1. Price rules set (Season, T-330d)

- **Who and what:** Pricing manager: approve floors, ceilings and explainable rules.
- **Systems:** Offer engine.
- **Data in:** Fare structure; Market positioning.
- **Model:** none at this step.
- **Decision gate:** Rules explainable and legal? ✓ Activate rule set · ✗ Back to compliance review
- **Writes back:** Offer engine: price rule set version.

### 2. Shopping request (T-330d to T-1d)

- **Who and what:** Offer engine (automatic): score willingness-to-pay for this request.
- **Systems:** Offer engine, RM system.
- **Data in:** Request context (route, dates, channel); Bid price from RM; Competitor fares.
- **Model:** predicts *Probability of booking at each price point* with willingness-to-pay model + price optimiser. Output: Price that maximises expected revenue above bid price.
- **Decision gate:** Price inside floor and ceiling? ✓ Return the offer · ✗ Clip to the rule limit
- **Writes back:** Booking channel: offer with price; Offer log: price and reason.

### 3. Daily review (Every day)

- **Who and what:** Revenue analyst: yield and conversion review by market.
- **Systems:** RM system, BI dashboards.
- **Data in:** Offers shown and taken; Revenue per market.
- **Model:** none at this step.
- **Decision gate:** Beats the fixed-ladder control? ✓ Widen the test · ✗ Roll market back to ladder
- **Writes back:** Offer engine: market on or off.

## Human in the loop and fallback

- **Human in the loop:** Pricing manager approves every rule set; analysts can switch a market back to the fixed ladder in one step.
- **Fallback:** Fixed fare ladder (filed fares) with RM booking limits.

## KPIs that move

- **Yield:** +1.5% vs control markets (illustrative)
- **Conversion:** 3.1% look-to-book (illustrative)
- **Price complaints:** No rise vs control (illustrative)

## Cost of a wrong decision

**Both errors cost about the same.**

- **False positive:** Price too high: shopper leaves, seat may fly empty or sell lower later.
- **False negative:** Price too low: revenue left on the table, may train shoppers to wait.
- **Threshold rule:** Never price below the RM bid price; test against a control group before widening.

## Guard rails

- Explainable price rules
- GDPR profiling rules for EU customers
- No pricing on protected attributes

## Connected flows

- [Commercial UC1: Demand forecasting for revenue management](05-uc1-demand-forecasting-for-revenue-management.md)
- [Digital UC1: Personalised search and offer ranking](11-uc1-personalised-search-and-offer-ranking.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
