# 07 · UC3 Fuel price and cost forecasting for hedging

[Flows index](../README.md) · [Finance page](../../docs/07-finance.md#uc3-fuel-price-and-cost-forecasting-for-hedging) · [Interactive explorer](../index.html#07-uc3)

> Forecast fuel volume from the schedule and fuel price ranges from the market, so the treasury committee sees its exposure. The committee decides; the model never trades.

![End-to-end swimlane for Fuel price and cost forecasting for hedging](../svg/07-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Monthly hedge cycle, the budget and reforecast calendar, or a large market move. |
| Who owns the decision | Treasury (hedge) committee |
| Who else acts | Fuel analyst: runs volume and price scenarios<br>Treasury dealer: executes trades the committee approved<br>Hedge committee: decides hedge ratio and instruments<br>Planning team: reads fuel cost for budget and forecast |
| Systems touched | Treasury management system, Market data feed, Planning and budgeting system, Network planning suite |
| Technique | Schedule-based burn model for volume, time-series and scenario simulation for price and FX, combined into cost after hedges. |
| Maturity, wave, risk | Proven, Wave 3, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Volume forecast**<br>Monthly, 24 months out | Fuel volume burned per month, 24 months ahead | Planned block hours by type<br>Burn per block hour by type<br>Fleet entry and exit dates<br>Seasonal load effect on burn | Schedule changes next season<br>Actual burn and weather |
| 2 | **Price scenarios**<br>Weekly | Jet fuel price distribution per month ahead | Forward curve today<br>Implied volatility<br>Crack spread history<br>FX forwards | Future spot prices<br>Market shocks |
| 3 | **Hedge committee**<br>Monthly meeting | *No model: rule, review or person* | Hedged share per month<br>Cost under each scenario<br>Policy limits | Actual prices at settlement |
| 4 | **Cost forecast**<br>Monthly reforecast | Fuel cost after hedges and FX, per month | Hedged and open volume<br>Price scenarios<br>FX scenarios | Actual monthly fuel bill |
| 5 | **Quarterly review**<br>Each quarter end | *No model: rule, review or person* | Volume and price error<br>Hedge effectiveness result | · |

## Stage by stage

### 1. Volume forecast (Monthly, 24 months out)

- **Who and what:** Fuel analyst: forecast fuel burn from the schedule.
- **Systems:** Network planning suite, Data lakehouse.
- **Data in:** Planned schedule and fleet; Burn per sector by aircraft type; Fleet changes.
- **Model:** predicts *Fuel volume burned per month, 24 months ahead* with schedule-based burn model. Output: Tonnes per month with P10 to P90.
- **Decision gate:** Volume change under 5%? ✓ Keep exposure base · ✗ Send new exposure to treasury
- **Writes back:** Treasury system: forecast fuel exposure.

### 2. Price scenarios (Weekly)

- **Who and what:** Fuel analyst: simulate fuel price and FX ranges.
- **Systems:** Market data feed, Treasury management system.
- **Data in:** Crude and jet fuel forward curves; Jet fuel crack spread; FX rates and volatility.
- **Model:** predicts *Jet fuel price distribution per month ahead* with time-series plus scenario simulation. Output: P10, P50, P90 price per month.
- **Decision gate:** Exposure inside policy band? ✓ Hold current hedge ratio · ✗ Prepare hedge proposal
- **Writes back:** Treasury system: price scenarios.

### 3. Hedge committee (Monthly meeting)

- **Who and what:** Hedge committee: decide hedge ratio and instruments.
- **Systems:** Treasury management system.
- **Data in:** Exposure and scenarios; Market-risk policy limits; Current hedge book.
- **Model:** none at this step.
- **Decision gate:** Committee approves proposal? ✓ Dealer executes approved trades · ✗ Keep current hedges
- **Writes back:** Treasury system: approved hedge mandate.

### 4. Cost forecast (Monthly reforecast)

- **Who and what:** Planning team: fuel cost after hedges for the forecast.
- **Systems:** Planning and budgeting system, Treasury management system.
- **Data in:** Volume forecast; Price scenarios; Hedge book.
- **Model:** predicts *Fuel cost after hedges and FX, per month* with scenario roll-up of volume, price, hedges. Output: Cost range per month vs budget.
- **Decision gate:** Cost within budget band? ✓ Publish to the forecast · ✗ Flag variance to the CFO
- **Writes back:** Planning system: fuel cost forecast.

### 5. Quarterly review (Each quarter end)

- **Who and what:** Fuel analyst: forecast error and hedge effectiveness.
- **Systems:** Data lakehouse, Treasury management system.
- **Data in:** Actual fuel bills; Actual prices; Hedge settlements.
- **Model:** none at this step.
- **Decision gate:** Forecast error in band? ✓ Keep models · ✗ Recalibrate models
- **Writes back:** Model registry: error by horizon.

## Human in the loop and fallback

- **Human in the loop:** The hedge committee decides every hedge and dealers execute only approved trades; the model supplies ranges, never a trade.
- **Fallback:** Forward curve as the price forecast and last season's burn per block hour for volume.

## KPIs that move

- **Fuel cost forecast error:** Under 4% at 3 months (illustrative)
- **Hedge effectiveness:** Within the policy range (illustrative)
- **Volume forecast error:** Under 2% at 6 months (illustrative)

## Cost of a wrong decision

**Both errors cost about the same.**

- **False positive:** Forecast a price rise that does not come: hedge too much and pay above market.
- **False negative:** Miss a price spike: too little hedged and a fuel bill far over budget.
- **Threshold rule:** Show the committee the full range, not one number; hedge ratio stays inside the market-risk policy band.

## Guard rails

- Market-risk policy limits are hard
- Models support, never replace, the committee
- No automated trading

## Connected flows

- [Operations UC4: Fuel uplift prediction](01-uc4-fuel-uplift-prediction.md)
- [Operations UC3: Flight route and fuel optimisation](01-uc3-flight-route-and-fuel-optimisation.md)
- [Commercial UC5: Network and schedule planning simulation](05-uc5-network-and-schedule-planning-simulation.md)
- [Finance UC5: Finance copilot for close and variance commentary](07-uc5-finance-copilot-for-close-and-variance-commentary.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
