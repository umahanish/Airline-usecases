# 13 · UC3 Natural-language analytics (text-to-SQL)

[Flows index](../README.md) · [Data office page](../../docs/13-data-and-analytics-office.md#uc3-natural-language-analytics-text-to-sql) · [Interactive explorer](../index.html#13-uc3)

> Managers ask questions in plain words and get an answer with its query, written by an LLM over a governed semantic layer, never raw tables, with row-level security and logging.

![End-to-end swimlane for Natural-language analytics (text-to-SQL)](../svg/13-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A manager types a question in the BI assistant or chat; the weekly golden-question test run. |
| Who owns the decision | Head of analytics (data office) |
| Who else acts | Business manager: asks questions, acts on the answer<br>Analytics engineer: owns the semantic layer and metrics<br>Data steward: certifies metric definitions<br>Security officer: owns row-level security rules |
| Systems touched | BI assistant, Semantic layer, LLM gateway, Data warehouse (read-only) |
| Technique | LLM maps the question to governed metrics and dimensions, writes a query over the semantic layer, runs it read-only under the user's own access rights. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Question asked**<br>Per question | Metrics, dimensions and filters the question means | Words in the question<br>Glossary terms (load factor, RASK)<br>User role and team<br>Past questions from this user | Correct answer<br>Whether the metric exists |
| 2 | **Query written**<br>Seconds after question | Query over the semantic layer, read-only | Metric definitions from the semantic layer<br>Tables the user may read<br>Rows the user may see<br>Query cost estimate | Result values |
| 3 | **Answer shown**<br>Seconds after query | Plain answer citing the query and metric definitions | Result rows<br>Certified value for the same period<br>Definitions used<br>Data freshness | Decision the manager takes |
| 4 | **Golden question test**<br>Every week | *No model: rule, review or person* | Exact-answer accuracy<br>Security tests passed<br>Questions with no metric | · |

## Stage by stage

### 1. Question asked (Per question)

- **Who and what:** Business manager: map the question to governed metrics.
- **Systems:** BI assistant, Semantic layer, LLM gateway.
- **Data in:** Question text; Business glossary; Certified metric list.
- **Model:** predicts *Metrics, dimensions and filters the question means* with LLM intent mapping with glossary retrieval. Output: Mapped metrics with a confidence level.
- **Decision gate:** Maps to certified metrics? ✓ Write the query · ✗ Ask the user to clarify
- **Writes back:** Query log: question and mapping.

### 2. Query written (Seconds after question)

- **Who and what:** BI assistant (automatic): write and validate a read-only query.
- **Systems:** Semantic layer, Data warehouse (read-only).
- **Data in:** Mapped metrics and filters; Semantic model; User's row-level security policy.
- **Model:** predicts *Query over the semantic layer, read-only* with LLM query generation plus validator. Output: Query passing syntax, access and cost checks.
- **Decision gate:** Read-only, secure and in budget? ✓ Run under user's access · ✗ Refuse and explain why
- **Writes back:** Query log: query, user and policy applied.

### 3. Answer shown (Seconds after query)

- **Who and what:** Business manager: show the answer with its query and definitions.
- **Systems:** BI assistant, Data warehouse (read-only).
- **Data in:** Query result; Certified report values for the same metric; Metric definitions.
- **Model:** predicts *Plain answer citing the query and metric definitions* with LLM summary with a check vs certified reports. Output: Answer plus match or mismatch flag.
- **Decision gate:** Matches certified report? ✓ Show answer with query · ✗ Show with warning, route analyst
- **Writes back:** Query log: answer and check result; Analyst queue: flagged answer.

### 4. Golden question test (Every week)

- **Who and what:** Analytics engineer: run the golden questions and review flags.
- **Systems:** LLM evaluation suite, Semantic layer.
- **Data in:** Golden questions with known answers; Flagged answers and user feedback; Security test questions.
- **Model:** none at this step.
- **Decision gate:** Accuracy and security bar met? ✓ Keep assistant version · ✗ Limit to certified metrics
- **Writes back:** Semantic layer: new metrics backlog; LLM gateway: approved version.

## Human in the loop and fallback

- **Human in the loop:** Every answer shows its query and definitions; flagged answers go to an analyst; the user decides what to do with the number.
- **Fallback:** Certified dashboards and the analyst request queue.

## KPIs that move

- **Time to insight:** Minutes instead of 3 days (illustrative)
- **Analyst backlog:** -30% ad hoc requests (illustrative)
- **Golden-question accuracy:** 97% exact match (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Wrong number shown confidently and acted on: a bad route, staffing or pricing decision; a security leak if access fails.
- **False negative:** A correct answer refused or flagged: the manager waits for an analyst as before.
- **Threshold rule:** Read-only, row-level security always; when a result disagrees with a certified report, warn and route, never just show it.

## Guard rails

- Row-level security under the user's own access
- Read-only access, semantic layer only, never raw tables
- Every question, query and answer logged
- Answers always show the query and definitions

## Connected flows

- [Data office UC4: Metadata, lineage and catalogue enrichment](13-uc4-metadata-lineage-and-catalogue-enrichment.md)
- [Data office UC2: Data quality monitoring](13-uc2-data-quality-monitoring.md)
- [Finance UC5: Finance copilot for close and variance commentary](07-uc5-finance-copilot-for-close-and-variance-commentary.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
