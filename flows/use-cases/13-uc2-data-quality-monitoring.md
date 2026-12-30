# 13 · UC2 Data quality monitoring

[Flows index](../README.md) · [Data office page](../../docs/13-data-and-analytics-office.md#uc2-data-quality-monitoring) · [Interactive explorer](../index.html#13-uc2)

> Catch broken feeds before they silently corrupt models, by watching volumes, schemas and value distributions on every data product and stopping bad data at the door.

![End-to-end swimlane for Data quality monitoring](../svg/13-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Every pipeline run that lands data in a data product; feature drift checks before each model scoring batch. |
| Who owns the decision | Data platform lead |
| Who else acts | Data engineer on call: triages and fixes alerts<br>Data product owner: decides to quarantine or release<br>Model owners in other lines: told when inputs are bad<br>Data steward: keeps quality rules per product |
| Systems touched | Data observability tool, Data lakehouse, Data catalogue, Pipeline orchestrator |
| Technique | Anomaly detection on row counts, freshness, schema and value distributions per data product, with lineage to find who is affected. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Batch lands**<br>Every pipeline run | Batch volume or freshness is abnormal | Rows vs expected for this hour and day<br>Minutes late vs schedule<br>Columns added, dropped or retyped<br>Null share per column | Root cause upstream<br>Which reports read it next |
| 2 | **Distribution check**<br>Before model scoring | Feature distribution has shifted from baseline | Shift per feature vs training (PSI)<br>New category values<br>Out-of-range values (negative weights)<br>Unit changes (kg vs lb) | Effect on model accuracy<br>Business impact of scores |
| 3 | **Incident triage**<br>Within 1 hour of alert | Most likely upstream cause of the alert | Upstream tables in the lineage<br>Downstream models and reports<br>Recent deploys upstream<br>Alerts on sibling products | Time to fix |
| 4 | **Threshold tuning**<br>Every month | *No model: rule, review or person* | Alerts that were real<br>Incidents users saw before alerts<br>Alert count per product | · |

## Stage by stage

### 1. Batch lands (Every pipeline run)

- **Who and what:** Pipeline orchestrator (automatic): check volume, freshness and schema.
- **Systems:** Data observability tool, Pipeline orchestrator.
- **Data in:** Row counts and arrival time; Schema of the new batch; Same hour and weekday history.
- **Model:** predicts *Batch volume or freshness is abnormal* with seasonal anomaly detection on counts. Output: Anomaly score per check.
- **Decision gate:** Batch inside normal band? ✓ Publish to the data product · ✗ Quarantine batch, alert
- **Writes back:** Data lakehouse: batch published or quarantined; Data catalogue: quality status.

### 2. Distribution check (Before model scoring)

- **Who and what:** Data observability tool: check feature distributions for drift.
- **Systems:** Data observability tool, Feature store.
- **Data in:** Feature values for the scoring batch; Training baseline distributions.
- **Model:** predicts *Feature distribution has shifted from baseline* with drift tests per feature. Output: Drift score per feature and product.
- **Decision gate:** Drift under the set limit? ✓ Allow model scoring · ✗ Hold scoring, use fallback
- **Writes back:** Feature store: feature health flag; Model owners: drift alert.

### 3. Incident triage (Within 1 hour of alert)

- **Who and what:** Data engineer on call: find the cause and who is affected.
- **Systems:** Data catalogue, Data observability tool, Incident tool.
- **Data in:** Alert details; Lineage graph; Recent upstream changes.
- **Model:** predicts *Most likely upstream cause of the alert* with ranking over lineage and change events. Output: Ranked suspect sources.
- **Decision gate:** Downstream users affected? ✓ Raise incident, notify owners · ✗ Fix and close quietly
- **Writes back:** Incident tool: incident with affected list; Data catalogue: product status note.

### 4. Threshold tuning (Every month)

- **Who and what:** Data steward: review alerts that mattered and noise.
- **Systems:** Data observability tool, Data lakehouse.
- **Data in:** Alerts raised and outcomes; Incidents found by users first.
- **Model:** none at this step.
- **Decision gate:** Noise and misses inside target? ✓ Keep thresholds · ✗ Retune thresholds per product
- **Writes back:** Data observability: thresholds per product.

## Human in the loop and fallback

- **Human in the loop:** Product owner decides to release a quarantined batch; model owners decide whether to score on drifted data.
- **Fallback:** Fixed row-count and schema rules per pipeline, with models falling back to their last good scores.

## KPIs that move

- **Incidents caught before users:** 85% of incidents (illustrative)
- **Time to detect a broken feed:** Under 30 minutes (illustrative)
- **False alerts per week:** Under 5 per team (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Good batch quarantined: reports late, a model scores on yesterday's data, on-call time wasted.
- **False negative:** Bad batch passes: models and reports silently wrong for days, decisions made on bad numbers.
- **Threshold rule:** Tighter limits on products feeding live models and finance; looser on exploratory products to keep noise low.

## Guard rails

- Samples used for checks follow access rules
- Quarantined data never feeds a live model
- Lineage kept current for every data product

## Connected flows

- [Data office UC4: Metadata, lineage and catalogue enrichment](13-uc4-metadata-lineage-and-catalogue-enrichment.md)
- [Commercial UC1: Demand forecasting for revenue management](05-uc1-demand-forecasting-for-revenue-management.md)
- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
