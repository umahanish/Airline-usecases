# 07 · UC5 Finance copilot for close and variance commentary

[Flows index](../README.md) · [Finance page](../../docs/07-finance.md#uc5-finance-copilot-for-close-and-variance-commentary) · [Interactive explorer](../index.html#07-uc5)

> Draft month-end variance notes from governed numbers: text-to-SQL on a semantic model fetches the figures, the LLM only writes the words, a controller signs off.

![End-to-end swimlane for Finance copilot for close and variance commentary](../svg/07-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Month-end close calendar reaches the commentary window, once the ledger is locked. |
| Who owns the decision | Financial controller |
| Who else acts | Finance analyst: reviews and edits the drafted notes<br>Financial controller: approves the notes for the pack<br>Data steward: owns the certified metrics in the semantic model<br>Insider list owner: controls who sees unreleased results |
| Systems touched | ERP (general ledger), Semantic model and data warehouse, LLM gateway, Management reporting system |
| Technique | Text-to-SQL on a semantic model of certified metrics, then LLM drafting grounded in the query results. The LLM never does free maths. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Ledger locked**<br>Working day 1 to 3 | *No model: rule, review or person* | Locked actuals<br>Budget and last forecast | Late adjustments<br>Controller's view of causes |
| 2 | **Variance query**<br>Working day 3 to 4 | Query that returns the certified variance | Locked actuals and budget<br>Metric definitions and dimensions<br>Analyst's role and data access | Cause of each variance |
| 3 | **Draft commentary**<br>Working day 4 | Variance note grounded in the query results | Variance amounts by line<br>Driver data (block hours, load factor)<br>Prior notes and style | Controller's edits<br>Auditor questions |
| 4 | **Review and sign-off**<br>Working day 5 | *No model: rule, review or person* | Notes and their sources<br>Edits made | · |
| 5 | **After close**<br>Working day 6 to 10 | *No model: rule, review or person* | Edit distance per note<br>Query test pass rate | · |

## Stage by stage

### 1. Ledger locked (Working day 1 to 3)

- **Who and what:** Financial controller: lock the period and refresh certified metrics.
- **Systems:** ERP (general ledger), Semantic model and data warehouse.
- **Data in:** General ledger balances; Budget and forecast; Reconciliation status.
- **Model:** none at this step.
- **Decision gate:** Ledger locked, reconciled? ✓ Open commentary window · ✗ Wait, no drafting yet
- **Writes back:** Semantic model: period refreshed and certified.

### 2. Variance query (Working day 3 to 4)

- **Who and what:** Finance analyst: ask for variances in plain language.
- **Systems:** Semantic model and data warehouse, LLM gateway.
- **Data in:** Analyst's question; Certified metric definitions.
- **Model:** predicts *Query that returns the certified variance* with text-to-SQL on the semantic model. Output: Query and result, checked by test cases.
- **Decision gate:** Query uses certified metrics? ✓ Use the result · ✗ Analyst writes the query
- **Writes back:** Query log: question, query and result.

### 3. Draft commentary (Working day 4)

- **Who and what:** Finance analyst: draft variance notes from query results.
- **Systems:** LLM gateway, Management reporting system.
- **Data in:** Query results; Last month's approved notes; Operational drivers (capacity, fuel price).
- **Model:** predicts *Variance note grounded in the query results* with LLM drafting through the gateway. Output: Draft with every number linked to a query.
- **Decision gate:** Every number traced? ✓ Send draft to analyst · ✗ Block draft, flag numbers
- **Writes back:** Reporting system: draft notes for review.

### 4. Review and sign-off (Working day 5)

- **Who and what:** Financial controller: edit and approve the notes.
- **Systems:** Management reporting system.
- **Data in:** Draft notes; Analyst edits.
- **Model:** none at this step.
- **Decision gate:** Controller approves notes? ✓ Publish to management pack · ✗ Analyst rewrites
- **Writes back:** Reporting system: approved commentary.

### 5. After close (Working day 6 to 10)

- **Who and what:** Data steward: measure edits and query failures.
- **Systems:** LLM gateway, Data lakehouse.
- **Data in:** Edits per note; Failed or rejected queries; Time spent per note.
- **Model:** none at this step.
- **Decision gate:** Edits per note falling? ✓ Keep prompts and tests · ✗ Update prompts and tests
- **Writes back:** Evaluation set: new test questions.

## Human in the loop and fallback

- **Human in the loop:** The controller approves every note; numbers come only from certified queries and the analyst can replace any query.
- **Fallback:** Analysts write notes by hand from the standard variance report.

## KPIs that move

- **Days to close:** One working day faster (illustrative)
- **Analyst hours on commentary:** Down 40% (illustrative)
- **Numbers traced to a query:** 100%, a hard target (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** A wrong number or cause in an approved note: a bad decision or a misstatement in the pack.
- **False negative:** A good draft blocked: the analyst writes it by hand, an hour lost.
- **Threshold rule:** Block any draft with a number not traced to a certified query; speed never beats traceability.

## Guard rails

- Unreleased results are inside information: stay inside the boundary
- Access by role and insider list
- No free maths by the LLM

## Connected flows

- [Finance UC2: Revenue accounting reconciliation and anomaly detection](07-uc2-revenue-accounting-reconciliation-and-anomaly-detection.md)
- [Finance UC4: Invoice processing and accounts payable](07-uc4-invoice-processing-and-accounts-payable.md)
- [Data office UC3: Natural-language analytics (text-to-SQL)](13-uc3-natural-language-analytics-text-to-sql.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
