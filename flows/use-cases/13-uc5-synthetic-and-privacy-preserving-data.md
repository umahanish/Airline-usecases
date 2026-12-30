# 13 · UC5 Synthetic and privacy-preserving data

[Flows index](../README.md) · [Data office page](../../docs/13-data-and-analytics-office.md#uc5-synthetic-and-privacy-preserving-data) · [Interactive explorer](../index.html#13-uc5)

> Give vendors and test teams realistic passenger data without real people in it, by generating synthetic tables and proving they cannot be traced back before sharing.

![End-to-end swimlane for Synthetic and privacy-preserving data](../svg/13-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A vendor, test team or new project asks for passenger-like data through the data request process. |
| Who owns the decision | Head of data governance |
| Who else acts | Requesting team: states purpose, fields and volume<br>Data engineer: generates and masks the data<br>Privacy officer: approves release after the risk test<br>Vendor manager: makes sure the contract covers the data |
| Systems touched | Synthetic data tool, Data lakehouse, Data catalogue, Secure file exchange |
| Technique | Synthetic data generation fitted to production schemas and distributions, plus masking, then fidelity and re-identification tests before release. |
| Maturity, wave, risk | Emerging, Wave 3, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Request approved**<br>Day 0 to 2 | *No model: rule, review or person* | Purpose and duration<br>Fields asked for<br>PII class of each field<br>Data leaving Qatar or not | Fidelity the use needs<br>Re-identification risk |
| 2 | **Generate**<br>Day 2 to 5 | Synthetic tables matching real distributions | Column distributions<br>Links between tables (PNR to segments)<br>Business rules and valid codes<br>Rare categories to suppress | Utility for the test<br>Records too close to real people |
| 3 | **Privacy test**<br>Before any release | Chance a synthetic record reveals a real person | Distance from each synthetic row to nearest real row<br>Membership inference test result<br>Rare combinations present | What the vendor joins it with |
| 4 | **End of use**<br>Project end | *No model: rule, review or person* | Deleted on time or not<br>Was the data good enough | · |

## Stage by stage

### 1. Request approved (Day 0 to 2)

- **Who and what:** Privacy officer: approve purpose, fields and volume.
- **Systems:** Data catalogue.
- **Data in:** Request form; PII tags on the source tables; Contract with the vendor.
- **Model:** none at this step.
- **Decision gate:** Purpose needs only these fields? ✓ Generate synthetic set · ✗ Cut fields, ask again
- **Writes back:** Data catalogue: approved request.

### 2. Generate (Day 2 to 5)

- **Who and what:** Data engineer: fit generator and produce the synthetic set.
- **Systems:** Synthetic data tool, Data lakehouse.
- **Data in:** Production schema; Production distributions (in secure zone); Business rules (valid routes, fares).
- **Model:** predicts *Synthetic tables matching real distributions* with generative model fitted in the secure zone. Output: Synthetic set plus fidelity report.
- **Decision gate:** Fidelity inside agreed band? ✓ Run privacy tests · ✗ Refit generator
- **Writes back:** Data lakehouse: synthetic set in staging.

### 3. Privacy test (Before any release)

- **Who and what:** Privacy officer: test re-identification risk.
- **Systems:** Synthetic data tool, Data lakehouse.
- **Data in:** Synthetic set; Real records (secure zone only); Attack test results.
- **Model:** predicts *Chance a synthetic record reveals a real person* with nearest-neighbour and membership tests. Output: Re-identification risk vs the release limit.
- **Decision gate:** Risk below release limit? ✓ Release to requester · ✗ Mask more, regenerate
- **Writes back:** Secure file exchange: released set; Data catalogue: release record and risk.

### 4. End of use (Project end)

- **Who and what:** Vendor manager: confirm deletion and review the release.
- **Systems:** Data catalogue, Secure file exchange.
- **Data in:** Deletion certificate; Feedback on usefulness.
- **Model:** none at this step.
- **Decision gate:** Deletion confirmed in time? ✓ Close the request · ✗ Escalate under the contract
- **Writes back:** Data catalogue: request closed.

## Human in the loop and fallback

- **Human in the loop:** Privacy officer approves every request and every release; nothing leaves without the re-identification test.
- **Fallback:** Hand-made test data or masked extracts under a full data processing agreement.

## KPIs that move

- **Time to start a project:** 5 days instead of 6 weeks (illustrative)
- **Releases with real data exposed:** 0 (illustrative)
- **Requester satisfaction:** 4.2 out of 5 (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Risky set judged safe and released: a real passenger re-identified outside the airline, a breach and regulator report.
- **False negative:** Safe set judged risky: more masking or a delay, the project starts later.
- **Threshold rule:** Release only below a strict risk limit; suppress rare combinations (VIPs, small routes) even if fidelity drops.

## Guard rails

- Re-identification test before every release
- Generator trained only in the secure zone
- Cross-border rules for data leaving Qatar or the EU
- Contract and deletion date for every release

## Connected flows

- [Data office UC4: Metadata, lineage and catalogue enrichment](13-uc4-metadata-lineage-and-catalogue-enrichment.md)
- [Data office UC1: Customer 360 and identity resolution](13-uc1-customer-360-and-identity-resolution.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
