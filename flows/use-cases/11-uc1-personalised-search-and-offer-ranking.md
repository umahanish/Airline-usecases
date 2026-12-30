# 11 · UC1 Personalised search and offer ranking

[Flows index](../README.md) · [Digital page](../../docs/11-digital-and-e-commerce.md#uc1-personalised-search-and-offer-ranking) · [Interactive explorer](../index.html#11-uc1)

> Rank itineraries and bundles for each shopping session so the option this shopper is most likely to book sits at the top, instead of one flight list for everyone.

![End-to-end swimlane for Personalised search and offer ranking](../svg/11-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A shopper searches on the website, the app or a direct NDC channel; re-ranked when they sign in, change dates or return to manage a booking. |
| Who owns the decision | Head of digital product (shopping and booking) |
| Who else acts | Digital product owner: owns the ranking policy and A/B tests<br>Revenue analyst: checks ranking never undercuts RM availability<br>Privacy officer: approves consent rules for profiling<br>Data scientist: trains and monitors the ranking models |
| Systems touched | Shopping engine, Offer engine, Customer data platform, Booking channels (web, app, NDC) |
| Technique | Learning-to-rank on itineraries and bundles, with a session-only model for anonymous shoppers and a profile model for consented signed-in members. |
| Maturity, wave, risk | Proven, Wave 1, Tier 3: customer-facing |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Early shopping**<br>T-330d to T-21d | Itinerary booked in this session (per result) | Days to departure<br>Trip length and Saturday stay<br>Party size and children<br>Device and point of sale<br>Results clicked so far in this session<br>Price and stops per itinerary | Shopper identity (unless signed in and consented)<br>Whether this session books<br>Which bundle they would pick |
| 2 | **Signed-in shopping**<br>T-330d to T-1d | Itinerary and bundle booked (per option) | Profiling consent given or not<br>Usual cabin and fare family<br>Preferred departure time band<br>Loyalty tier<br>Past routes flown<br>Everything from stage 1 | Whether they book here or elsewhere<br>Bags they will actually carry |
| 3 | **Close-in shopping**<br>T-21d to T-1d | Flexible or upper-cabin fare booked | Days to departure (short)<br>Weekday return, no Saturday stay<br>Repeat searches in last 48 hours<br>Seats left per cabin<br>Corporate booking code present | Final price after RM re-optimises<br>Whether the trip is cancelled |
| 4 | **Manage booking**<br>T-30d to T-1d | Add-on bought in this manage-booking visit | Fare family and bag allowance<br>Seats already chosen<br>Party size<br>Seat map fill on the flight<br>Add-ons declined before | Check-in time<br>Gate upgrades for operational reasons |
| 5 | **A/B review**<br>Every two weeks | *No model: rule, review or person* | Conversion lift by arm<br>Revenue per session by arm<br>Lift on mobile and top hub markets | · |

## Stage by stage

### 1. Early shopping (T-330d to T-21d)

- **Who and what:** Shopping engine (automatic): rank results for an anonymous leisure search.
- **Systems:** Shopping engine, Offer engine.
- **Data in:** Search request (route, dates, party); Session clickstream; Offers and prices from the offer engine.
- **Model:** predicts *Itinerary booked in this session (per result)* with learning-to-rank on session context only. Output: Ranked list with booking probability per itinerary.
- **Decision gate:** Ranking model healthy and fresh? ✓ Show ranked results · ✗ Fall back to default sort
- **Writes back:** Shopping engine: ranked result list; Ranking log: shown order and click.

### 2. Signed-in shopping (T-330d to T-1d)

- **Who and what:** Shopping engine (automatic): re-rank with consented profile and history.
- **Systems:** Shopping engine, Customer data platform, Loyalty system.
- **Data in:** Signed-in profile and consent flags; Past bookings and cabin choices; Loyalty tier.
- **Model:** predicts *Itinerary and bundle booked (per option)* with learning-to-rank with profile features. Output: Ranked itinerary and bundle pairs.
- **Decision gate:** Profiling consent on record? ✓ Use profile ranking · ✗ Use session-only ranking
- **Writes back:** Shopping engine: personalised ranking; Ranking log: model version and consent.

### 3. Close-in shopping (T-21d to T-1d)

- **Who and what:** Shopping engine (automatic): rank for urgent, often business, travel.
- **Systems:** Shopping engine, Offer engine, RM system.
- **Data in:** Close-in search request; Seat availability by cabin; Repeat searches for the same route.
- **Model:** predicts *Flexible or upper-cabin fare booked* with close-in learning-to-rank variant. Output: Ranked list weighted to flexible fares.
- **Decision gate:** Ranked fares still in RM stock? ✓ Show ranked results · ✗ Drop closed fares, re-sort
- **Writes back:** Shopping engine: close-in ranking.

### 4. Manage booking (T-30d to T-1d)

- **Who and what:** Merchandising platform: rank seat, bag and upgrade add-ons.
- **Systems:** Merchandising platform, PSS reservations.
- **Data in:** Booked itinerary and fare family; Seat map fill; Add-ons already bought.
- **Model:** predicts *Add-on bought in this manage-booking visit* with learning-to-rank on add-on catalogue. Output: Ranked add-ons with expected margin.
- **Decision gate:** Offer cap for journey reached? ✓ Show default add-ons only · ✗ Show ranked add-ons
- **Writes back:** PSS: purchased ancillaries (EMD); Offer log: shown and taken.

### 5. A/B review (Every two weeks)

- **Who and what:** Digital product owner: compare ranked arm against control arm.
- **Systems:** Experimentation platform, Data lakehouse.
- **Data in:** Sessions, bookings and revenue by arm; Results by device and top markets.
- **Model:** none at this step.
- **Decision gate:** Lift holds past novelty effect? ✓ Widen rollout · ✗ Keep control, review model
- **Writes back:** Experimentation platform: traffic split.

## Human in the loop and fallback

- **Human in the loop:** The product owner approves every traffic split and can switch ranking off by market; revenue analysts can pin RM-closed fares out of the list.
- **Fallback:** Default sort (price, then departure time) with the standard bundle order.

## KPIs that move

- **Look-to-book conversion:** +2% vs control arm (illustrative)
- **Revenue per session:** +1.5% vs control arm (illustrative)
- **Share of sessions personalised:** 38% signed in and consented (illustrative)

## Cost of a wrong decision

**Both errors cost about the same.**

- **False positive:** Pushes an option the shopper does not want to the top: more scrolling, lower conversion, shopper leaves for a travel agent site.
- **False negative:** Hides the option they would have booked lower down: lost booking or a lower-revenue fare sold.
- **Threshold rule:** Never hide the cheapest option or reorder price display rules; ship only on a lift that holds past two weeks.

## Guard rails

- GDPR consent for profiling of EU users; cookie rules
- Same price for the same offer context, ranking only reorders
- No ranking on protected attributes or proxies such as nationality
- Cheapest and fastest options always visible

## Connected flows

- [Commercial UC2: Continuous and dynamic pricing](05-uc2-continuous-and-dynamic-pricing.md)
- [Commercial UC4: Ancillary offer and bundle personalisation](05-uc4-ancillary-offer-and-bundle-personalisation.md)
- [Loyalty UC2: Next best offer for earn and burn](12-uc2-next-best-offer-for-earn-and-burn.md)
- [Data office UC1: Customer 360 and identity resolution](13-uc1-customer-360-and-identity-resolution.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
