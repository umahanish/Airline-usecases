# 10 · UC1 Safety report analytics

[Flows index](../README.md) · [Corporate page](../../docs/10-corporate.md#uc1-safety-report-analytics) · [Interactive explorer](../index.html#10-uc1)

> Classify each confidential safety report as it arrives, find emerging hazard clusters across reports and flight data events, and give the safety review board cited summaries.

![End-to-end swimlane for Safety report analytics](../svg/10-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A crew member, engineer or ground staff files an occurrence or hazard report; weekly trend run and monthly safety review board. |
| Who owns the decision | Director of safety |
| Who else acts | Safety officer: confirms category, severity and mandatory reporting<br>Safety review board: accepts hazards and mitigations<br>Reporter: files the report, identity protected<br>Line owner: carries out the mitigation |
| Systems touched | Safety management system, Flight data monitoring, LLM gateway, Data lakehouse |
| Technique | NLP classification to the hazard taxonomy, de-identification, clustering and trend alerts against exposure, and LLM summaries that cite report ids. |
| Maturity, wave, risk | Emerging, Wave 1, Tier 1: flight safety, human always decides |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Report filed**<br>Within hours | Hazard category and suggested severity | Report text (de-identified)<br>Occurrence type ticked<br>Aircraft type and phase of flight<br>Location and date | Investigation findings<br>Root cause<br>Related flight data events |
| 2 | **Weekly trends**<br>Every week | Emerging hazard cluster above baseline rate | Report embeddings and categories<br>Exceedance events by fleet and airport<br>Flights flown (exposure)<br>Audit findings open | Cause of the cluster<br>Whether it is a real hazard |
| 3 | **Review board**<br>Every month | Summary of each hazard citing report ids | Reports in the cluster<br>Severity assessed by safety officers<br>Existing mitigations | Effect of the mitigation |
| 4 | **Mitigation check**<br>Every quarter | *No model: rule, review or person* | Rate per exposure before and after<br>New reports on the hazard | · |

## Stage by stage

### 1. Report filed (Within hours)

- **Who and what:** Safety officer: suggest category and severity, protect identity.
- **Systems:** Safety management system, LLM gateway.
- **Data in:** Report free text; Reporter's ticked occurrence type; Flight and aircraft details.
- **Model:** predicts *Hazard category and suggested severity* with text classifier to the hazard taxonomy. Output: Top categories with confidence.
- **Decision gate:** Possible mandatory report? ✓ Safety officer reviews now · ✗ Queue for weekly triage
- **Writes back:** Safety management system: suggested category.

### 2. Weekly trends (Every week)

- **Who and what:** Safety analyst: find clusters rising above baseline.
- **Systems:** Data lakehouse, Flight data monitoring.
- **Data in:** Categorised reports to date; Flight data exceedance events; Audit findings.
- **Model:** predicts *Emerging hazard cluster above baseline rate* with clustering + rate change test per exposure. Output: Cluster with rate vs baseline.
- **Decision gate:** Cluster above baseline rate? ✓ Open hazard for review · ✗ Keep monitoring
- **Writes back:** Safety management system: hazard candidate.

### 3. Review board (Every month)

- **Who and what:** Safety review board: cited summary for the board to decide.
- **Systems:** Safety management system, LLM gateway.
- **Data in:** Hazard candidates; Linked reports and events.
- **Model:** predicts *Summary of each hazard citing report ids* with large-tier LLM over linked reports. Output: Summary checked for citations.
- **Decision gate:** Board accepts the hazard? ✓ Add hazard and mitigation · ✗ Close with reason
- **Writes back:** Safety management system: hazard register entry.

### 4. Mitigation check (Every quarter)

- **Who and what:** Director of safety: check the hazard rate after mitigation.
- **Systems:** Data lakehouse, Safety management system.
- **Data in:** Reports and events after the mitigation.
- **Model:** none at this step.
- **Decision gate:** Rate down after mitigation? ✓ Close the hazard · ✗ Escalate the mitigation
- **Writes back:** Safety management system: hazard status.

## Human in the loop and fallback

- **Human in the loop:** Safety officers confirm every category and severity, decide mandatory reports to the authority, and the board decides every hazard; the model only sorts and summarises.
- **Fallback:** Safety officers read and code every report by hand, with monthly manual trend tables.

## KPIs that move

- **Time to spot an emerging hazard:** 2 weeks, was 3 months (illustrative)
- **Reports triaged within 24 hours:** 95% (illustrative)
- **Category agreement with officers:** 88% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Flag a cluster that is noise: safety analysts spend time on a non-hazard.
- **False negative:** Miss a serious report or a real trend: a hazard goes unmitigated and may become an accident.
- **Threshold rule:** Tier 1: low threshold for alerts and every report still read by a person; the model never closes a report.

## Guard rails

- Just-culture confidentiality, reporter identity protected
- Mandatory reporting to the authority stays human
- Reports stay inside the company platform
- Safety oversight (Tier 1), human always decides

## Connected flows

- [Crew UC4: Fatigue risk modelling](09-uc4-fatigue-risk-modelling.md)
- [Engineering UC3: Technical log and defect text mining](03-uc3-technical-log-and-defect-text-mining.md)
- [Operations UC5: OCC copilot (GenAI)](01-uc5-occ-copilot-genai.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
