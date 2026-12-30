# 12 · UC3 Breakage and liability forecasting

[Flows index](../README.md) · [Loyalty page](../../docs/12-loyalty.md#uc3-breakage-and-liability-forecasting) · [Interactive explorer](../index.html#12-uc3)

> Forecast how many issued miles will never be used, by cohort, so finance books the deferred revenue liability correctly and auditors can follow the method.

![End-to-end swimlane for Breakage and liability forecasting](../svg/12-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Month-end close, a proposed change to expiry or earning rules, and the annual audit. |
| Who owns the decision | Loyalty finance controller |
| Who else acts | Finance controller: books the liability and breakage revenue<br>Data scientist: builds and back-tests the cohort models<br>External auditor: reviews method and assumptions<br>Loyalty product manager: proposes rule changes |
| Systems touched | Loyalty system, Finance general ledger, Data lakehouse |
| Technique | Cohort survival models of redemption and expiry by accrual month, member segment and earn source, kept explainable for audit under IFRS 15. |
| Maturity, wave, risk | Proven, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Miles issued**<br>Each accrual month | Share of this cohort's miles never redeemed | Earn source (flight, card, hotel)<br>Member tier and tenure<br>Member redeemed before or not<br>Expiry rule for this cohort<br>Balance after this accrual | Future redemptions<br>Future rule changes<br>Members who will close accounts |
| 2 | **Month-end close**<br>Working day 1 to 3 | Miles to be redeemed per cohort, rest of life | Redemptions in the month vs forecast<br>Cohort age<br>Value per mile by reward type | Redemptions next month<br>Audit adjustments |
| 3 | **Rule change test**<br>Before any rule change | Breakage and liability under the new rule | Members and miles affected<br>Past behaviour after rule changes<br>Current breakage per cohort | Real member reaction<br>Regulator or press response |
| 4 | **Audit back-test**<br>Every year | *No model: rule, review or person* | Forecast vs actual per cohort<br>Assumption changes in the year | · |

## Stage by stage

### 1. Miles issued (Each accrual month)

- **Who and what:** Data scientist: estimate breakage for this month's cohort.
- **Systems:** Loyalty system, Data lakehouse.
- **Data in:** Miles issued by source; Member segment and tier; Expiry rules.
- **Model:** predicts *Share of this cohort's miles never redeemed* with cohort survival model. Output: Breakage rate with confidence band.
- **Decision gate:** Rate inside last year's band? ✓ Use in month-end close · ✗ Analyst reviews the cohort
- **Writes back:** Data lakehouse: cohort breakage estimate.

### 2. Month-end close (Working day 1 to 3)

- **Who and what:** Finance controller: value the liability across all cohorts.
- **Systems:** Finance general ledger, Data lakehouse.
- **Data in:** Open balances by cohort; Breakage rates per cohort; Value per mile (stand-alone price).
- **Model:** predicts *Miles to be redeemed per cohort, rest of life* with updated survival curves per cohort. Output: Deferred revenue and breakage revenue.
- **Decision gate:** Change explained by drivers? ✓ Post journal entry · ✗ Hold, controller investigates
- **Writes back:** Finance ledger: deferred revenue journal; Close pack: breakage commentary.

### 3. Rule change test (Before any rule change)

- **Who and what:** Loyalty product manager: simulate a change to expiry or earn rules.
- **Systems:** Data lakehouse, Loyalty system.
- **Data in:** Proposed rule; Response to past rule changes; Member counts affected.
- **Model:** predicts *Breakage and liability under the new rule* with scenario run of survival models. Output: Liability change with low and high case.
- **Decision gate:** Change approved by finance? ✓ Launch with notice to members · ✗ Drop or redesign the rule
- **Writes back:** Loyalty system: new rule version and date.

### 4. Audit back-test (Every year)

- **Who and what:** External auditor: compare forecast breakage with actuals.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Actual expiry and redemption by cohort; Past forecasts; Model documentation.
- **Model:** none at this step.
- **Decision gate:** Method accepted by audit? ✓ Sign off the estimate · ✗ Restate method, adjust
- **Writes back:** Model registry: audit result and version.

## Human in the loop and fallback

- **Human in the loop:** The finance controller owns every posted number; auditors review the method yearly; rule changes need loyalty and finance approval.
- **Fallback:** Last approved breakage rates per cohort, rolled forward, with a controller adjustment.

## KPIs that move

- **Breakage forecast error:** Within 1 point per cohort (illustrative)
- **Audit adjustments:** None in the year (illustrative)
- **Close time for loyalty liability:** Day 2 of close (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Breakage over-estimated: revenue booked too early, then reversed when members redeem, an audit finding and a restatement.
- **False negative:** Breakage under-estimated: liability too high, revenue recognised late, profit understated for years.
- **Threshold rule:** Lean prudent on breakage; any change above a set size needs driver evidence before it is posted.

## Guard rails

- IFRS 15 and audit review of the method
- Explainable model over a few extra accuracy points
- Model version and assumptions logged per close

## Connected flows

- [Finance UC2: Revenue accounting reconciliation and anomaly detection](07-uc2-revenue-accounting-reconciliation-and-anomaly-detection.md)
- [Loyalty UC2: Next best offer for earn and burn](12-uc2-next-best-offer-for-earn-and-burn.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
