# 06 · UC4 Dangerous goods and special cargo checks

[Flows index](../README.md) · [Cargo page](../../docs/06-cargo.md#uc4-dangerous-goods-and-special-cargo-checks) · [Interactive explorer](../index.html#06-uc4)

> Rules check every dangerous goods declaration, a small classifier flags descriptions that may hide undeclared dangerous goods, and RAG answers staff questions. A trained person always decides.

![End-to-end swimlane for Dangerous goods and special cargo checks](../svg/06-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A booking or document set arrives with a commodity description, or with a dangerous goods or special cargo code. |
| Who owns the decision | Trained dangerous goods acceptance agent |
| Who else acts | DG acceptance agent: inspects and accepts or refuses<br>DG specialist: reviews flagged descriptions<br>Load controller: places DG and notifies the captain<br>Cargo safety manager: reviews occurrences and thresholds |
| Systems touched | Cargo management system, DG rules engine, Regulation search (RAG), Load control system |
| Technique | Rules engine for the regulation, a small NLP classifier for risky descriptions, RAG over the current regulation edition. No fine-tuning: the rules change every year. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 1: flight safety, human always decides |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Booking screen**<br>T-72h to T-24h | Description likely hides undeclared DG | Description text<br>Tariff code vs description<br>Declared DG or not<br>Shipper's past findings<br>Lane and destination rules | Package marks and labels<br>Acceptance checklist result<br>Screening result |
| 2 | **Declaration check**<br>T-24h to T-6h | *No model: rule, review or person* | UN number, class and packing group<br>Net quantity per package<br>Passenger or cargo aircraft only<br>Aircraft type on the booking | Physical package condition |
| 3 | **Physical acceptance**<br>T-6h to T-3h | Answer to the staff question, with citation | Checklist items done<br>Marks and labels seen<br>Rules engine result<br>Risk flag from stage 1 | Loading position |
| 4 | **Load planning**<br>T-3h to T-60m | *No model: rule, review or person* | DG class and quantity<br>Positions and compatible neighbours | · |
| 5 | **Occurrence review**<br>T+1d to T+30d | *No model: rule, review or person* | Undeclared DG found later<br>Flags that were false | · |

## Stage by stage

### 1. Booking screen (T-72h to T-24h)

- **Who and what:** DG specialist: flag descriptions that may hide DG.
- **Systems:** Cargo management system, DG rules engine.
- **Data in:** Commodity description; Tariff code; Shipper and forwarder history.
- **Model:** predicts *Description likely hides undeclared DG* with small NLP classifier on description text. Output: Risk score with the matching terms.
- **Decision gate:** Description risk below flag? ✓ Normal acceptance path · ✗ Flag for DG specialist
- **Writes back:** Cargo management system: DG risk flag.

### 2. Declaration check (T-24h to T-6h)

- **Who and what:** DG rules engine (automatic): check the DG declaration against rules.
- **Systems:** DG rules engine, Cargo management system.
- **Data in:** Shipper's declaration; Current regulation edition; State and operator variations.
- **Model:** none at this step.
- **Decision gate:** Declaration passes rules? ✓ Book for DG acceptance · ✗ Return to shipper
- **Writes back:** Cargo management system: DG booking status.

### 3. Physical acceptance (T-6h to T-3h)

- **Who and what:** DG acceptance agent: inspect packages, ask the regulation search.
- **Systems:** Regulation search (RAG), Warehouse system.
- **Data in:** Packages, marks and labels; Acceptance checklist; Staff question.
- **Model:** predicts *Answer to the staff question, with citation* with RAG over the current regulation edition. Output: Answer with paragraph and edition cited.
- **Decision gate:** Trained person accepts? ✓ Accept, sign the checklist · ✗ Refuse, hold the shipment
- **Writes back:** Cargo management system: acceptance signed by agent.

### 4. Load planning (T-3h to T-60m)

- **Who and what:** Load controller: place DG and notify the captain.
- **Systems:** Load control system.
- **Data in:** Accepted DG list; Segregation rules; Aircraft hold positions.
- **Model:** none at this step.
- **Decision gate:** Segregation rules met? ✓ Issue captain notification · ✗ Re-plan positions
- **Writes back:** Load control: DG positions; Captain notification (NOTOC).

### 5. Occurrence review (T+1d to T+30d)

- **Who and what:** Cargo safety manager: review missed and false flags.
- **Systems:** Safety reporting system, Model registry.
- **Data in:** DG occurrence reports; Flags and their outcome.
- **Model:** none at this step.
- **Decision gate:** No missed DG found? ✓ Keep thresholds · ✗ Report, lower the flag line
- **Writes back:** Safety reporting system: DG occurrence.

## Human in the loop and fallback

- **Human in the loop:** A trained person decides every acceptance; the model and RAG never approve or refuse, and every flag override is logged with a reason.
- **Fallback:** Full manual acceptance checklist and the printed regulation; every DG declaration is checked by hand.

## KPIs that move

- **DG screening time:** Down 30% per declaration (illustrative)
- **Undeclared DG found before loading:** Up 2x (illustrative)
- **DG safety events:** Zero, a hard target (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Flag a harmless shipment: a specialist review and a delay of an hour or two.
- **False negative:** Miss hidden DG: a fire or leak risk in flight, a safety occurrence and possible fines.
- **Threshold rule:** Set the flag line low and accept many false flags; the model never replaces the trained acceptance check.

## Guard rails

- Safety critical: the LLM never approves acceptance
- Rules engine and RAG use the current regulation edition only
- Training records required for every acceptance agent

## Connected flows

- [Cargo UC3: Document and declaration extraction](06-uc3-document-and-declaration-extraction.md)
- [Cargo UC5: ULD build-up optimisation](06-uc5-uld-build-up-optimisation.md)
- [Ground UC5: Load control and weight-and-balance assistant](02-uc5-load-control-and-weight-and-balance-assistant.md)
- [Corporate UC1: Safety report analytics](10-uc1-safety-report-analytics.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
