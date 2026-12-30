# 07 · UC2 Revenue accounting reconciliation and anomaly detection

[Flows index](../README.md) · [Finance page](../../docs/07-finance.md#uc2-revenue-accounting-reconciliation-and-anomaly-detection) · [Interactive explorer](../index.html#07-uc2)

> Match every flown coupon to the money received, flag fare, tax and proration errors, and let an LLM explain each exception for the person who fixes it.

![End-to-end swimlane for Revenue accounting reconciliation and anomaly detection](../svg/07-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Flight close sends the flown coupons; sales reports and partner airline billings arrive on their own cycles. |
| Who owns the decision | Revenue accounting manager |
| Who else acts | Revenue accountant: works exceptions and proposes fixes<br>Approver: signs every adjustment (not the person who proposed it)<br>Interline billing analyst: raises and answers partner disputes<br>Financial controller: signs off the revenue close |
| Systems touched | Revenue accounting system, ERP (general ledger), Interline clearing house, DCS (flown data) |
| Technique | Matching rules first, anomaly detection on fare, tax and proration, and an LLM that drafts the reason for each exception from the matched records. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Sale reported**<br>Booking to departure | Ticket fare or tax looks wrong at sale | Fare, taxes and currency<br>Channel and agent<br>Settlement amount and date | Which coupons fly<br>Partner billing<br>Refunds |
| 2 | **Coupon flown**<br>T+7h to T+48h | Coupon unmatched or prorated wrongly | Coupon flown on which flight<br>Fare basis and route<br>Proration agreement with partners<br>Tax rules by country | Partner's own billing<br>Later refunds or exchanges |
| 3 | **Exception explained**<br>T+2d to T+30d | Plain reason for the exception, citing records | Matched records<br>Rule broken and amount<br>Similar exceptions fixed before | Approver's decision |
| 4 | **Interline billing**<br>T+30d to T+90d | Partner billing is wrong or will be disputed | Partner's billed amount<br>Own prorated value<br>Past disputes with the partner | Partner's answer to a rejection |
| 5 | **Month-end close**<br>Each month end | *No model: rule, review or person* | Leakage found and recovered<br>Open exceptions<br>Days to close | · |

## Stage by stage

### 1. Sale reported (Booking to departure)

- **Who and what:** Revenue accountant: match tickets sold to money received.
- **Systems:** Revenue accounting system, Payment gateway.
- **Data in:** Ticket sales by channel; Agent sales reports; Payment settlements.
- **Model:** predicts *Ticket fare or tax looks wrong at sale* with anomaly detection on fare and tax. Output: Anomaly score with the likely cause.
- **Decision gate:** Sale matches the payment? ✓ Hold as unearned revenue · ✗ Open a sales exception
- **Writes back:** Revenue accounting: unearned revenue per ticket.

### 2. Coupon flown (T+7h to T+48h)

- **Who and what:** Revenue accounting system: match flown coupons and prorate.
- **Systems:** Revenue accounting system, DCS (flown data).
- **Data in:** Flown coupons from flight close; Proration rules and agreements; Ticket record.
- **Model:** predicts *Coupon unmatched or prorated wrongly* with matching rules plus anomaly scoring. Output: Exception with amount and rule broken.
- **Decision gate:** Coupon matched and prorated? ✓ Recognise the revenue · ✗ Exception queue with reason
- **Writes back:** Revenue accounting: revenue recognised; ERP: revenue journal.

### 3. Exception explained (T+2d to T+30d)

- **Who and what:** Revenue accountant: LLM drafts why the exception happened.
- **Systems:** Revenue accounting system, LLM gateway.
- **Data in:** Exception record; Ticket, coupon and payment history; Rule that failed.
- **Model:** predicts *Plain reason for the exception, citing records* with LLM over matched records via the gateway. Output: Draft note with record ids, no new numbers.
- **Decision gate:** Approver agrees with the fix? ✓ Post adjustment, logged · ✗ Return to accountant
- **Writes back:** ERP: approved adjustment journal.

### 4. Interline billing (T+30d to T+90d)

- **Who and what:** Interline billing analyst: check partner billings before settling.
- **Systems:** Interline clearing house, Revenue accounting system.
- **Data in:** Partner billings; Own flown and prorated coupons; Billing agreements.
- **Model:** predicts *Partner billing is wrong or will be disputed* with anomaly model on billed vs own value. Output: Difference and dispute probability.
- **Decision gate:** Billing inside tolerance? ✓ Settle through clearing · ✗ Reject with evidence
- **Writes back:** Clearing house: accept or reject billing.

### 5. Month-end close (Each month end)

- **Who and what:** Financial controller: review leakage and open exceptions.
- **Systems:** Revenue accounting system, ERP (general ledger).
- **Data in:** Open exceptions by age; Adjustments posted; Unearned revenue balance.
- **Model:** none at this step.
- **Decision gate:** Open items under threshold? ✓ Sign off revenue close · ✗ Escalate before sign-off
- **Writes back:** ERP: revenue close signed off.

## Human in the loop and fallback

- **Human in the loop:** Every adjustment needs a human approver who is not the person who proposed it; the LLM only explains, it never posts.
- **Fallback:** Matching rules and manual exception review without anomaly scores or drafted reasons.

## KPIs that move

- **Revenue leakage recovered:** 0.3% of passenger revenue (illustrative)
- **Days to close:** From 8 to 5 working days (illustrative)
- **Exceptions over 60 days old:** Down 50% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Flag a correct coupon: an accountant's time spent proving nothing is wrong.
- **False negative:** Miss a wrong proration or tax: money lost to a partner or a tax authority, found late or never.
- **Threshold rule:** Rank exceptions by amount at risk and work the top first; never auto-post a fix.

## Guard rails

- Full audit trail for every match and adjustment
- Segregation of duties: proposer is never approver
- LLM explains only, never calculates or posts

## Connected flows

- [Finance UC1: Payment fraud detection](07-uc1-payment-fraud-detection.md)
- [Finance UC4: Invoice processing and accounts payable](07-uc4-invoice-processing-and-accounts-payable.md)
- [Finance UC5: Finance copilot for close and variance commentary](07-uc5-finance-copilot-for-close-and-variance-commentary.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
