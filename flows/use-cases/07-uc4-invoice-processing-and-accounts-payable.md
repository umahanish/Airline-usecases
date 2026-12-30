# 07 · UC4 Invoice processing and accounts payable

[Flows index](../README.md) · [Finance page](../../docs/07-finance.md#uc4-invoice-processing-and-accounts-payable) · [Interactive explorer](../index.html#07-uc4)

> Read supplier invoices, check each line against the contract and against what really happened (did the aircraft land there?), and send only exceptions to a person.

![End-to-end swimlane for Invoice processing and accounts payable](../svg/07-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A supplier invoice arrives (fuel, ground handling, airport and navigation charges, catering, maintenance). |
| Who owns the decision | Accounts payable manager |
| Who else acts | AP clerk: reviews extraction and match exceptions<br>Budget owner: approves invoices for their cost centre<br>Treasury: runs the payment run<br>Supplier: answers disputes with evidence |
| Systems touched | Accounts payable system, Document AI service, ERP (general ledger), Flight movement records, Contract repository |
| Technique | Document AI extraction, rule checks against contracts, then an anomaly model that checks each charge against actual flight movements. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Invoice received**<br>Day 0 | Invoice fields and line items | Invoice image and text<br>Supplier and template history<br>Currency and tax fields | Contract match<br>Whether the service happened |
| 2 | **Contract match**<br>Day 0 to day 1 | *No model: rule, review or person* | Contract rate per service<br>Order and receipt quantities<br>Tolerance rules | Whether the service happened as billed |
| 3 | **Check against ops**<br>Day 1 to day 3 | Charge does not match what happened | Landings at that airport that day<br>Aircraft weight class flown<br>Turn time and services logged<br>Similar invoices from the supplier | Supplier's answer to a dispute |
| 4 | **Approval and posting**<br>Day 3 to day 10 | *No model: rule, review or person* | Amount and cost centre<br>Approval limit of the approver | · |
| 5 | **Recovery review**<br>Monthly | *No model: rule, review or person* | Overcharges recovered<br>False flags<br>Overcharges found by audit | · |

## Stage by stage

### 1. Invoice received (Day 0)

- **Who and what:** Document AI service (automatic): extract header and line items.
- **Systems:** Document AI service, Accounts payable system.
- **Data in:** Invoice PDF or e-invoice; Supplier master data.
- **Model:** predicts *Invoice fields and line items* with OCR plus LLM extraction to a schema. Output: Value and confidence per field.
- **Decision gate:** Fields above confidence? ✓ Create the invoice record · ✗ Clerk keys missing fields
- **Writes back:** AP system: invoice captured.

### 2. Contract match (Day 0 to day 1)

- **Who and what:** AP clerk: match rates to contract and order.
- **Systems:** Accounts payable system, Contract repository.
- **Data in:** Contract rate cards; Purchase orders; Goods or service receipts.
- **Model:** none at this step.
- **Decision gate:** Rates match the contract? ✓ Mark lines as matched · ✗ Flag rate overcharge
- **Writes back:** AP system: match status per line.

### 3. Check against ops (Day 1 to day 3)

- **Who and what:** AP clerk: check charges against flight movements.
- **Systems:** Flight movement records, Accounts payable system.
- **Data in:** Actual movements by airport; Aircraft registration and weight; Handling and turn times.
- **Model:** predicts *Charge does not match what happened* with movement match plus anomaly model. Output: Lines flagged with amount and evidence.
- **Decision gate:** Charges match movements? ✓ Route for approval · ✗ Dispute with evidence
- **Writes back:** AP system: dispute raised with supplier.

### 4. Approval and posting (Day 3 to day 10)

- **Who and what:** Budget owner: approve and post the invoice.
- **Systems:** Accounts payable system, ERP (general ledger).
- **Data in:** Matched invoice; Approval limits.
- **Model:** none at this step.
- **Decision gate:** Approver signs off? ✓ Post, add to payment run · ✗ Return to AP clerk
- **Writes back:** ERP: invoice posted; AP system: due for payment run.

### 5. Recovery review (Monthly)

- **Who and what:** Accounts payable manager: review overcharges caught and missed.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Disputes won and lost; Supplier credit notes; Audit findings.
- **Model:** none at this step.
- **Decision gate:** Recovery above target? ✓ Keep thresholds · ✗ Retune and retrain
- **Writes back:** Model registry: precision and recovery.

## Human in the loop and fallback

- **Human in the loop:** Every exception is cleared by a person and every invoice approved by its budget owner; a supplier's bank details change only after a call-back check.
- **Fallback:** Manual keying and standard match against order and receipt, with sample audits of airport and handling charges.

## KPIs that move

- **Cost per invoice:** Down 50% (illustrative)
- **Overcharges caught:** 0.8% of airport and handling spend (illustrative)
- **Invoices with no human touch:** 60% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Dispute a correct charge: supplier friction and a late-payment risk.
- **False negative:** Pay a charge for a landing or service that never happened: money gone.
- **Threshold rule:** Flag any charge with no matching movement; for small amounts, batch disputes per supplier to limit friction.

## Guard rails

- Segregation of duties: capture, approve and pay by different people
- Bank detail changes never taken from invoice text
- Audit trail on every match

## Connected flows

- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)
- [Corporate UC2: Contract review and obligation tracking](10-uc2-contract-review-and-obligation-tracking.md)
- [Corporate UC3: Spend analytics and supplier risk](10-uc3-spend-analytics-and-supplier-risk.md)
- [Finance UC2: Revenue accounting reconciliation and anomaly detection](07-uc2-revenue-accounting-reconciliation-and-anomaly-detection.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
