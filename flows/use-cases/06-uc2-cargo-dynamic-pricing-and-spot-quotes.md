# 06 · UC2 Cargo dynamic pricing and spot quotes

[Flows index](../README.md) · [Cargo page](../../docs/06-cargo.md#uc2-cargo-dynamic-pricing-and-spot-quotes) · [Interactive explorer](../index.html#06-uc2)

> Give forwarders an instant spot quote that balances win probability against the value of the space, instead of a slow manual rate request.

![End-to-end swimlane for Cargo dynamic pricing and spot quotes](../svg/06-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A forwarder asks for a spot rate on a digital booking channel or the cargo booking portal. |
| Who owns the decision | Cargo pricing manager |
| Who else acts | Pricing manager: sets floors, ceilings and contract rates<br>Sales desk: handles quotes outside the rules<br>Competition lawyer: reviews data sources and rate rules<br>Forwarder: accepts or declines the quote |
| Systems touched | Cargo management system, Cargo booking channels, Pricing engine |
| Technique | Win-probability model per quote plus a price optimiser that never goes below the bid price for the space. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Rate rules set**<br>Season, T-6m | *No model: rule, review or person* | Lane cost per kg<br>Contract rates by forwarder | Live demand<br>Space left per flight |
| 2 | **Spot quote**<br>T-14d to T-24h | Forwarder accepts the quote at this rate | Lane, commodity and product<br>Chargeable weight and density<br>Days to departure<br>Free payload forecast (P20)<br>Forwarder's past win rate<br>Public market rate index | Whether the forwarder books<br>Whether the shipment tenders<br>Final free payload |
| 3 | **Close-in space**<br>T-24h to T-6h | Value of 1 kg of space left on this flight | Free payload minus expected tenders<br>Late demand on the lane<br>Hours to cut-off | Offloads at final load<br>Final bag weights |
| 4 | **Weekly review**<br>Every week | *No model: rule, review or person* | Win rate by lane<br>Yield per kg vs control | · |

## Stage by stage

### 1. Rate rules set (Season, T-6m)

- **Who and what:** Pricing manager: approve floors, ceilings and contract rates.
- **Systems:** Pricing engine.
- **Data in:** Contract and allotment rates; Cost per kg by route; Public market rate index.
- **Model:** none at this step.
- **Decision gate:** Rules cleared by legal? ✓ Activate rate rules · ✗ Back to legal review
- **Writes back:** Pricing engine: rate rule version.

### 2. Spot quote (T-14d to T-24h)

- **Who and what:** Pricing engine (automatic): score win chance at each rate.
- **Systems:** Pricing engine, Cargo management system.
- **Data in:** Quote request (lane, weight, volume, product); Capacity forecast from 06-uc1; Quote win and loss history.
- **Model:** predicts *Forwarder accepts the quote at this rate* with win-probability model + price optimiser. Output: Rate that maximises expected margin over bid.
- **Decision gate:** Rate above floor and bid? ✓ Return instant quote · ✗ Route to the sales desk
- **Writes back:** Booking channel: quote with validity; Quote log: rate, reason and outcome.

### 3. Close-in space (T-24h to T-6h)

- **Who and what:** Pricing engine (automatic): re-price space left on the flight.
- **Systems:** Pricing engine, Cargo management system.
- **Data in:** Space left after show-up forecast; Late quote requests.
- **Model:** predicts *Value of 1 kg of space left on this flight* with bid-price update from close-in demand. Output: Bid price per kg, for example 1.10 per kg.
- **Decision gate:** Space left above forecast? ✓ Lower rate to fill · ✗ Hold rate, protect space
- **Writes back:** Pricing engine: bid price per flight.

### 4. Weekly review (Every week)

- **Who and what:** Pricing manager: yield and win rate vs control lanes.
- **Systems:** Data lakehouse, BI dashboards.
- **Data in:** Quotes, wins and flown revenue; Control lanes on manual quotes.
- **Model:** none at this step.
- **Decision gate:** Beats manual-quote control? ✓ Add more lanes · ✗ Roll lane back to manual
- **Writes back:** Pricing engine: lane on or off.

## Human in the loop and fallback

- **Human in the loop:** Pricing manager approves every rule set; quotes outside the floor, ceiling or size limit go to a person on the sales desk.
- **Fallback:** Published spot rate sheet per lane, with manual quotes from the sales desk.

## KPIs that move

- **Yield per kg:** +3% vs control lanes (illustrative)
- **Spot quote win rate:** From 22% to 30% (illustrative)
- **Quote response time:** Under 5 seconds (illustrative)

## Cost of a wrong decision

**Both errors cost about the same.**

- **False positive:** Rate too high: forwarder books with a competitor and the space flies empty.
- **False negative:** Rate too low: space sold cheaply that a later, better-paying shipment wanted.
- **Threshold rule:** Never quote below the bid price per kg; widen lanes only after beating a manual-quote control.

## Guard rails

- Competition law: no rate exchange with competitors
- Only public or licensed market rate data
- Contract rates override spot logic

## Connected flows

- [Cargo UC1: Cargo capacity and demand forecasting](06-uc1-cargo-capacity-and-demand-forecasting.md)
- [Commercial UC2: Continuous and dynamic pricing](05-uc2-continuous-and-dynamic-pricing.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
