# 06 · UC3 Document and declaration extraction

[Flows index](../README.md) · [Cargo page](../../docs/06-cargo.md#uc3-document-and-declaration-extraction) · [Interactive explorer](../index.html#06-uc3)

> Read air waybills, invoices and customs forms into structured fields with a confidence score, so staff check exceptions instead of typing every document.

![End-to-end swimlane for Document and declaration extraction](../svg/06-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A forwarder sends or uploads shipment documents for a booked shipment. |
| Who owns the decision | Cargo documentation supervisor |
| Who else acts | Documentation agent: reviews low-confidence fields<br>Customs filing agent: files the advance cargo declaration<br>Acceptance agent: checks pieces and weight against the waybill<br>Forwarder: corrects documents when asked |
| Systems touched | Cargo management system, Document AI service, Customs filing system, Warehouse system |
| Technique | Document AI (OCR plus LLM extraction) into a fixed schema, with confidence per field, rule checks and human review below a threshold. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Documents received**<br>T-72h to T-24h | Field values (shipper, consignee, goods, weight) | Document images and text<br>Document type<br>Forwarder template history<br>Booking reference | Measured pieces and weight<br>Customs response |
| 2 | **Cross-check**<br>T-24h to T-8h | Document set is inconsistent or incomplete | Weight and pieces on each document<br>Goods description vs tariff code<br>Consignee on each document | Measured weight<br>Customs risk result |
| 3 | **Advance filing**<br>T-12h to T-6h | *No model: rule, review or person* | Declared goods and parties<br>Filing deadline for the destination | Physical inspection result |
| 4 | **Warehouse acceptance**<br>T-6h to T-3h | *No model: rule, review or person* | Measured weight and volume<br>Pieces counted | · |
| 5 | **Correction loop**<br>T+1d to T+30d | *No model: rule, review or person* | Error rate per field and template<br>Holds caused by data errors | · |

## Stage by stage

### 1. Documents received (T-72h to T-24h)

- **Who and what:** Document AI service (automatic): extract fields from waybill and invoices.
- **Systems:** Document AI service, Cargo management system.
- **Data in:** Scanned or emailed waybill; Commercial invoice and packing list; Booking record.
- **Model:** predicts *Field values (shipper, consignee, goods, weight)* with OCR plus LLM extraction to a schema. Output: Value and confidence per field.
- **Decision gate:** All fields above confidence? ✓ Auto-fill the waybill record · ✗ Send to review queue
- **Writes back:** Cargo management system: waybill fields.

### 2. Cross-check (T-24h to T-8h)

- **Who and what:** Documentation agent: check documents agree with the booking.
- **Systems:** Cargo management system, Document AI service.
- **Data in:** Extracted fields; Booking weight, pieces and route.
- **Model:** predicts *Document set is inconsistent or incomplete* with rule checks plus mismatch classifier. Output: Mismatch flags with the field and reason.
- **Decision gate:** Documents agree? ✓ Ready for filing · ✗ Ask forwarder to correct
- **Writes back:** Cargo management system: document status.

### 3. Advance filing (T-12h to T-6h)

- **Who and what:** Customs filing agent: file the advance cargo declaration.
- **Systems:** Customs filing system, Cargo management system.
- **Data in:** Checked waybill fields; Customs response.
- **Model:** none at this step.
- **Decision gate:** Filing accepted by customs? ✓ Clear for acceptance · ✗ Hold shipment, fix fields
- **Writes back:** Customs filing system: advance declaration.

### 4. Warehouse acceptance (T-6h to T-3h)

- **Who and what:** Acceptance agent: weigh and measure pieces against waybill.
- **Systems:** Warehouse system, Cargo management system.
- **Data in:** Scale weight; Dimension scan; Piece count.
- **Model:** none at this step.
- **Decision gate:** Pieces and weight match? ✓ Accept, issue receipt · ✗ Amend waybill, refile
- **Writes back:** Cargo management system: shipment accepted.

### 5. Correction loop (T+1d to T+30d)

- **Who and what:** Data scientist: turn human corrections into labels.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Fields corrected by agents; Customs holds and their cause.
- **Model:** none at this step.
- **Decision gate:** Field error under target? ✓ Keep thresholds · ✗ Raise thresholds, retrain
- **Writes back:** Model registry: accuracy per field.

## Human in the loop and fallback

- **Human in the loop:** Any field below its confidence threshold is checked by a person; customs and security filings are always submitted by an agent.
- **Fallback:** Manual keying from the documents, with the electronic waybill message where the forwarder sends one.

## KPIs that move

- **Acceptance time per shipment:** Down from 25 to 8 minutes (illustrative)
- **Fields keyed by hand:** Down 70% (illustrative)
- **Customs holds from data errors:** Down 40% (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** A correct field sent to review: a few minutes of agent time.
- **False negative:** A wrong field passed as confident: wrong customs or security filing, a held shipment or a fine.
- **Threshold rule:** Set high confidence thresholds on filing fields (parties, goods, weight) and lower ones on internal fields.

## Guard rails

- Customs and security filing accuracy is a legal duty
- A person files; the model never submits
- Documents kept per retention rules

## Connected flows

- [Cargo UC4: Dangerous goods and special cargo checks](06-uc4-dangerous-goods-and-special-cargo-checks.md)
- [Data office UC2: Data quality monitoring](13-uc2-data-quality-monitoring.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
