# 03 · UC3 Technical log and defect text mining

[Flows index](../README.md) · [Engineering page](../../docs/03-engineering-mro.md#uc3-technical-log-and-defect-text-mining) · [Interactive explorer](../index.html#03-uc3)

> Code free-text defect write-ups to ATA chapters and find repeats on the same aircraft or across the fleet, as advice to engineers.

![End-to-end swimlane for Technical log and defect text mining](../svg/03-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A new technical log entry or work order closure, plus a weekly fleet reliability run. |
| Who owns the decision | Technical services reliability engineer |
| Who else acts | Pilot: writes the defect in the technical log<br>Line engineer: confirms the code and rectifies<br>Reliability engineer: opens investigations on clusters<br>Technical records: keeps the approved record |
| Systems touched | MIS (maintenance information system), Electronic technical log, Reliability programme database |
| Technique | NLP classification and clustering of pilot and engineer write-ups to ATA chapters, then an LLM summary of repeat patterns. |
| Maturity, wave, risk | Emerging, Wave 1, Tier 1: flight safety, human always decides |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Entry written**<br>On arrival | ATA chapter and defect type of the write-up | Words in the write-up<br>Aircraft type and tail<br>Fault codes in the same flight | Engineer's fix<br>Root cause<br>Final ATA code |
| 2 | **Repeat check**<br>Before next departure | Write-up repeats a recent defect on this tail | Similar entries on this tail<br>Same ATA in recent days<br>Fixes tried and parts changed<br>Deferred defects open | Whether today's fix works |
| 3 | **Fleet reliability**<br>Every week | Defect clusters above the fleet alert level | Clusters by ATA, type and station<br>Trend vs fleet alert level<br>Removals linked to clusters | Root cause of the cluster |
| 4 | **Learning loop**<br>Every month | *No model: rule, review or person* | Accuracy by ATA chapter<br>Missed repeats | · |

## Stage by stage

### 1. Entry written (On arrival)

- **Who and what:** Line engineer: suggest the ATA chapter for the write-up.
- **Systems:** Electronic technical log, MIS (maintenance information system).
- **Data in:** Defect free text; Tail and flight; Fault messages near that time.
- **Model:** predicts *ATA chapter and defect type of the write-up* with fine-tuned text classifier. Output: Top 3 ATA codes with confidence.
- **Decision gate:** Classifier confidence high? ✓ Pre-fill code for engineer · ✗ Engineer codes manually
- **Writes back:** MIS: suggested ATA code (engineer confirms).

### 2. Repeat check (Before next departure)

- **Who and what:** Line engineer: check if this defect is a repeat.
- **Systems:** MIS (maintenance information system).
- **Data in:** Defects on this tail, last 30 days; Fixes already tried.
- **Model:** predicts *Write-up repeats a recent defect on this tail* with text similarity plus rules. Output: Repeat likelihood with linked entries.
- **Decision gate:** Likely repeat defect? ✓ Flag repeat, call tech services · ✗ Normal rectification
- **Writes back:** MIS: repeat-defect flag and links.

### 3. Fleet reliability (Every week)

- **Who and what:** Reliability engineer: cluster defects and summarise patterns.
- **Systems:** MIS (maintenance information system), Reliability programme database.
- **Data in:** Week's write-ups and work orders; Deferred defects; Component removals.
- **Model:** predicts *Defect clusters above the fleet alert level* with embeddings clustering plus cited LLM summary. Output: Cluster, trend and summary citing entries.
- **Decision gate:** Cluster above alert level? ✓ Open reliability investigation · ✗ Keep watching
- **Writes back:** Reliability programme database: investigation; MIS: engineering review request.

### 4. Learning loop (Every month)

- **Who and what:** Data scientist: retrain on engineer corrections.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Codes changed by engineers; Confirmed repeats.
- **Model:** none at this step.
- **Decision gate:** Accuracy inside band? ✓ Keep model version · ✗ Retrain with corrections
- **Writes back:** Model registry: accuracy by ATA chapter.

## Human in the loop and fallback

- **Human in the loop:** Engineers confirm every code and decide every repeat action; the approved technical record is written by people only.
- **Fallback:** Manual coding and the reliability programme's standard monthly review.

## KPIs that move

- **Repeat defect rate:** -20% (illustrative)
- **Troubleshooting time on repeats:** -25% (illustrative)
- **ATA coding accuracy:** 93% top 1 (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Flag a repeat that is not: engineers spend time on a deeper look they did not need.
- **False negative:** Miss a repeat: the same fix is tried again, the defect returns and may become a safety issue.
- **Threshold rule:** Flag repeats at low confidence and let the engineer dismiss; the model never replaces the repeat defect procedure.

## Guard rails

- The approved technical record is the truth
- LLM output advisory and cited
- Repeat defect procedure unchanged

## Connected flows

- [Engineering UC1: Predictive maintenance on aircraft systems](03-uc1-predictive-maintenance-on-aircraft-systems.md)
- [Engineering UC4: Engineer troubleshooting assistant (GenAI)](03-uc4-engineer-troubleshooting-assistant-genai.md)
- [Corporate UC1: Safety report analytics](10-uc1-safety-report-analytics.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
