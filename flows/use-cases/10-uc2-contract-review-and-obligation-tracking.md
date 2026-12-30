# 10 · UC2 Contract review and obligation tracking

[Flows index](../README.md) · [Corporate page](../../docs/10-corporate.md#uc2-contract-review-and-obligation-tracking-legal-and-procurement) · [Interactive explorer](../index.html#10-uc2)

> Extract clauses, dates and service levels from handling, fuel, airport and leasing contracts into a register, check suppliers against them, and alert before renewal deadlines.

![End-to-end swimlane for Contract review and obligation tracking](../svg/10-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A contract or amendment is signed or loaded; monthly supplier performance data arrives; a renewal date comes into view. |
| Who owns the decision | General counsel |
| Who else acts | Contract lawyer: confirms extracted fields and signs off answers<br>Category manager: owns the supplier and the renewal<br>Procurement analyst: raises service credit claims<br>Finance: books credits and penalties |
| Systems touched | Contract repository, Obligation register, Supplier performance data, LLM gateway |
| Technique | LLM extraction of clauses, dates and service levels into a register with page citations, rule checks against performance data, and RAG for questions. |
| Maturity, wave, risk | Proven, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Contract loaded**<br>On signature | Clause, date and service level fields with page | Contract text and amendments<br>Contract type (handling, fuel, lease)<br>Counterparty and governing law<br>Signed date | Supplier performance<br>Renewal intent<br>Disputes |
| 2 | **Monthly performance**<br>Every month | *No model: rule, review or person* | Service level targets per contract<br>Actual performance this month<br>Amount billed vs contract rate | Supplier's response<br>Dispute outcome |
| 3 | **Renewal window**<br>180 to 90 days before | Renewal brief: deadline, options, leverage | Notice period and deadline<br>Auto-renewal clause<br>Breaches in the term<br>Annual spend | Market prices at tender<br>Supplier's offer |
| 4 | **Legal question**<br>Any time | Grounded answer citing contract and page | Clauses retrieved with contract and page<br>User's access rights | Legal advice outcome |

## Stage by stage

### 1. Contract loaded (On signature)

- **Who and what:** Contract lawyer: extract clauses, dates and service levels.
- **Systems:** Contract repository, LLM gateway, Obligation register.
- **Data in:** Contract and amendments; Contract type and counterparty.
- **Model:** predicts *Clause, date and service level fields with page* with large-tier LLM extraction to a schema. Output: Fields with page citation and confidence.
- **Decision gate:** Lawyer confirms the fields? ✓ Add to obligation register · ✗ Lawyer corrects fields
- **Writes back:** Obligation register: dates, service levels, penalties.

### 2. Monthly performance (Every month)

- **Who and what:** Procurement analyst: check suppliers against service levels.
- **Systems:** Obligation register, Supplier performance data.
- **Data in:** Supplier performance data; Invoices billed; Service levels from the register.
- **Model:** none at this step.
- **Decision gate:** Penalty clause triggered? ✓ Analyst raises a credit claim · ✗ No action
- **Writes back:** Obligation register: breach and credit due.

### 3. Renewal window (180 to 90 days before)

- **Who and what:** Category manager: alert before the notice deadline.
- **Systems:** Obligation register, Contract repository.
- **Data in:** Expiry and notice dates; Performance history; Spend under the contract.
- **Model:** predicts *Renewal brief: deadline, options, leverage* with LLM summary over register and clauses. Output: Brief citing clauses and breach history.
- **Decision gate:** Notice deadline in 90 days? ✓ Alert the category manager · ✗ Keep watching
- **Writes back:** Obligation register: renewal task with owner.

### 4. Legal question (Any time)

- **Who and what:** Contract lawyer: ask across contracts, get cited clauses.
- **Systems:** Contract repository, LLM gateway.
- **Data in:** Question; Retrieved clauses the user may see.
- **Model:** predicts *Grounded answer citing contract and page* with RAG with access control. Output: Answer plus citations.
- **Decision gate:** Answer cites the clause? ✓ Show answer to the lawyer · ✗ Open the contract instead
- **Writes back:** Question log: sources cited.

## Human in the loop and fallback

- **Human in the loop:** A lawyer confirms every extracted field and signs off any answer used as advice; procurement raises claims and category managers decide renewals.
- **Fallback:** Manual contract register in a spreadsheet with calendar reminders kept by legal.

## KPIs that move

- **Missed renewal deadlines:** Zero, was 4 a year (illustrative)
- **Service credits recovered:** 1.2 million a year (illustrative)
- **Extraction accuracy:** 96% of fields correct (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Wrong date or clause extracted: an early alert or a credit claim the contract does not support.
- **False negative:** Notice deadline missed: auto-renewal at old terms or a penalty clause never enforced.
- **Threshold rule:** Alert early, at 180 days, and a lawyer confirms every date field; a missed renewal costs more than a spare alert.

## Guard rails

- Legal privilege: stays inside the company boundary
- Lawyer signs off
- Access control per contract

## Connected flows

- [Finance UC4: Invoice processing and accounts payable](07-uc4-invoice-processing-and-accounts-payable.md)
- [Corporate UC3: Spend analytics and supplier risk](10-uc3-spend-analytics-and-supplier-risk.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
