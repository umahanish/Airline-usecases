# 10 · UC3 Spend analytics and supplier risk

[Flows index](../README.md) · [Corporate page](../../docs/10-corporate.md#uc3-spend-analytics-and-supplier-risk) · [Interactive explorer](../index.html#10-uc3)

> Classify every spend line, flag unusual spend against contracts and activity, and watch critical suppliers for signs of failure before supply stops.

![End-to-end swimlane for Spend analytics and supplier risk](../svg/10-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Daily purchase orders and invoices; monthly spend review; daily external risk feed for suppliers. |
| Who owns the decision | Chief procurement officer |
| Who else acts | Buyer: reviews unclear spend lines and anomalies<br>Category manager: owns savings and contingency plans<br>Supplier risk analyst: reviews risk alerts<br>Finance: confirms invoice and payment data |
| Systems touched | ERP procurement, Supplier master, External risk feed, Data lakehouse, BI dashboards |
| Technique | Text classification of spend lines to a category taxonomy, anomaly detection on price and volume, and news and financial signals for supplier risk. |
| Maturity, wave, risk | Proven, Wave 3, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Spend posted**<br>Every day | Spend category per line | Line description and amount<br>Supplier and their usual category<br>Cost centre<br>Contract linked or not | Whether the spend was justified |
| 2 | **Monthly review**<br>Every month | Unusual spend vs contract and history | Price vs contract rate<br>Volume vs flights flown<br>Spend outside contracts<br>Split orders under approval limits | Reason behind the anomaly |
| 3 | **Supplier risk watch**<br>Every day | Supplier failure or disruption in 90 days | Financial filings and ratings<br>Negative news events<br>Late deliveries trend<br>Sole source or not | Actual supplier failure |
| 4 | **Quarterly review**<br>Every quarter | *No model: rule, review or person* | Savings from anomaly reviews<br>Risk alerts that came true | · |

## Stage by stage

### 1. Spend posted (Every day)

- **Who and what:** Buyer: classify each purchase and invoice line.
- **Systems:** ERP procurement, Data lakehouse.
- **Data in:** Purchase order lines; Invoice lines; Supplier master.
- **Model:** predicts *Spend category per line* with text classifier on line descriptions. Output: Category with confidence.
- **Decision gate:** Confidence above threshold? ✓ Post the category · ✗ Buyer reviews the line
- **Writes back:** Data lakehouse: classified spend cube.

### 2. Monthly review (Every month)

- **Who and what:** Category manager: flag unusual spend and missed savings.
- **Systems:** BI dashboards, Data lakehouse.
- **Data in:** Classified spend; Contract rates; Flown activity.
- **Model:** predicts *Unusual spend vs contract and history* with anomaly detection on price and volume. Output: Anomaly score with the driver.
- **Decision gate:** Anomaly above threshold? ✓ Open review for the buyer · ✗ No action
- **Writes back:** ERP procurement: review task on the supplier.

### 3. Supplier risk watch (Every day)

- **Who and what:** Supplier risk analyst: score failure risk for critical suppliers.
- **Systems:** External risk feed, Supplier master.
- **Data in:** News and financial signals; Delivery performance; Sole-source flags.
- **Model:** predicts *Supplier failure or disruption in 90 days* with risk classifier on news and finance signals. Output: Risk band with reasons.
- **Decision gate:** Critical supplier at high risk? ✓ Start the contingency plan · ✗ Keep on the watch list
- **Writes back:** Supplier master: risk rating and reason.

### 4. Quarterly review (Every quarter)

- **Who and what:** Chief procurement officer: check savings and alerts against outcomes.
- **Systems:** BI dashboards.
- **Data in:** Savings booked; Alerts and what happened.
- **Model:** none at this step.
- **Decision gate:** Alerts worth the effort? ✓ Keep thresholds · ✗ Retune thresholds
- **Writes back:** Model registry: precision of alerts.

## Human in the loop and fallback

- **Human in the loop:** Buyers and analysts review every anomaly and risk alert; category managers decide contingency plans and supplier changes.
- **Fallback:** Spend reports from the ERP by general ledger code and annual supplier reviews.

## KPIs that move

- **Spend under management:** 85% of spend (illustrative)
- **Savings from anomaly reviews:** 2% of reviewed spend (illustrative)
- **Supply disruptions from failures:** -50% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** False alarm on spend or a supplier: buyer time wasted, a supplier relationship strained.
- **False negative:** Missed supplier failure: a critical part or service stops and flights are affected.
- **Threshold rule:** Lower the risk threshold for sole-source and critical suppliers; keep it higher for easily replaced spend.

## Guard rails

- Low risk (Tier 4), no personal data in spend analysis
- Supplier decisions stay with procurement
- External feeds licensed for use

## Connected flows

- [Corporate UC2: Contract review and obligation tracking](10-uc2-contract-review-and-obligation-tracking.md)
- [Finance UC4: Invoice processing and accounts payable](07-uc4-invoice-processing-and-accounts-payable.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
