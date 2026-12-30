# 13 · UC4 Metadata, lineage and catalogue enrichment

[Flows index](../README.md) · [Data office page](../../docs/13-data-and-analytics-office.md#uc4-metadata-lineage-and-catalogue-enrichment) · [Interactive explorer](../index.html#13-uc4)

> Draft table descriptions and PII tags with an LLM, map lineage from query logs, and show which table is the truth, with data stewards signing off every tag.

![End-to-end swimlane for Metadata, lineage and catalogue enrichment](../svg/13-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A new table or column is registered, a schema changes, or the weekly scan of query logs finds new usage. |
| Who owns the decision | Head of data governance |
| Who else acts | Data steward: reviews and signs off descriptions and tags<br>Data engineer: registers new tables and pipelines<br>Privacy officer: owns PII classes and access rules<br>Analysts in every line: search and reuse data products |
| Systems touched | Data catalogue, LLM gateway, Data lakehouse, Access management |
| Technique | LLM-generated descriptions and PII tagging from schema and samples, plus lineage mined from query logs, all reviewed by data stewards. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Table registered**<br>On registration | Plain description of table and each column | Column names and types<br>Source system<br>Pipeline transformations<br>Similar tables already described | How the table will be used<br>Steward judgement |
| 2 | **PII tagging**<br>On registration | PII class per column (none, contact, ID, health) | Value patterns in samples<br>Column name hints<br>Free-text columns<br>Tags on upstream columns | Personal data hidden in free text later<br>Steward decision |
| 3 | **Steward sign-off**<br>Within 5 working days | *No model: rule, review or person* | Model confidence per column<br>Upstream tags<br>Owner's stated purpose | · |
| 4 | **Lineage and usage**<br>Every week | Table is the trusted source for its subject | Tables read together<br>Users and reports per table<br>Copies of the same data<br>Freshness and quality status | Next quarter's usage |

## Stage by stage

### 1. Table registered (On registration)

- **Who and what:** Data engineer: draft a description for each table and column.
- **Systems:** Data catalogue, LLM gateway.
- **Data in:** Schema and column names; Pipeline code; Masked sample rows.
- **Model:** predicts *Plain description of table and each column* with LLM with retrieval of similar catalogue entries. Output: Draft description with confidence per column.
- **Decision gate:** Draft clear and specific? ✓ Queue for steward review · ✗ Ask the engineer to describe
- **Writes back:** Data catalogue: draft description.

### 2. PII tagging (On registration)

- **Who and what:** Data catalogue (automatic): tag columns holding personal data.
- **Systems:** Data catalogue, Access management.
- **Data in:** Column names and samples; PII class list; Pattern rules (email, passport, phone).
- **Model:** predicts *PII class per column (none, contact, ID, health)* with pattern rules plus LLM classifier. Output: Class and confidence per column.
- **Decision gate:** Clearly no personal data? ✓ Tag as non-PII, steward checks · ✗ Tag as PII, restrict access
- **Writes back:** Data catalogue: PII tag; Access management: restricted until signed off.

### 3. Steward sign-off (Within 5 working days)

- **Who and what:** Data steward: approve or correct descriptions and tags.
- **Systems:** Data catalogue, Access management.
- **Data in:** Draft descriptions; Proposed PII tags; Owner comments.
- **Model:** none at this step.
- **Decision gate:** Steward approves tags? ✓ Publish entry, set access · ✗ Correct tags, relabel
- **Writes back:** Data catalogue: approved entry; Training set: steward corrections.

### 4. Lineage and usage (Every week)

- **Who and what:** Data steward: map lineage and rank sources of truth.
- **Systems:** Data catalogue, Data lakehouse.
- **Data in:** Query logs; Pipeline run history; Certified data product list.
- **Model:** predicts *Table is the trusted source for its subject* with lineage mining plus usage ranking. Output: Rank per subject with duplicates flagged.
- **Decision gate:** One clear source of truth? ✓ Mark as certified source · ✗ Raise duplicate to owners
- **Writes back:** Data catalogue: lineage entry; Data catalogue: certified source mark.

## Human in the loop and fallback

- **Human in the loop:** No tag or description is published without a steward; anything that might be PII stays restricted until signed off.
- **Fallback:** Manual descriptions by owners and pattern-only PII rules.

## KPIs that move

- **Data product reuse:** +35% queries on certified products (illustrative)
- **Tables with approved descriptions:** 80% of active tables (illustrative)
- **PII columns found after sign-off:** Under 1 per quarter (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Non-PII column tagged as PII: access restricted, analysts wait for a steward to release it.
- **False negative:** PII column missed: personal data open to many users, a privacy breach and a regulator report.
- **Threshold rule:** When unsure, tag as PII and restrict; only a steward can remove a PII tag.

## Guard rails

- Steward sign-off on every PII tag
- LLM sees masked samples only
- PDPPL and GDPR classification rules
- Tag changes logged with reviewer

## Connected flows

- [Data office UC3: Natural-language analytics (text-to-SQL)](13-uc3-natural-language-analytics-text-to-sql.md)
- [Data office UC2: Data quality monitoring](13-uc2-data-quality-monitoring.md)
- [Data office UC5: Synthetic and privacy-preserving data](13-uc5-synthetic-and-privacy-preserving-data.md)
- [Data office UC1: Customer 360 and identity resolution](13-uc1-customer-360-and-identity-resolution.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
