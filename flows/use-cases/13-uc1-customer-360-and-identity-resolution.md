# 13 · UC1 Customer 360 and identity resolution

[Flows index](../README.md) · [Data office page](../../docs/13-data-and-analytics-office.md#uc1-customer-360-and-identity-resolution) · [Interactive explorer](../index.html#13-uc1)

> Join the five records one person has across booking, loyalty, web and support into one golden customer profile, tagged with the purposes each use is allowed for.

![End-to-end swimlane for Customer 360 and identity resolution](../svg/13-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Every new or changed PNR, loyalty profile, web account or contact record; a nightly batch re-match; a steward queue for unsure pairs. |
| Who owns the decision | Customer data product owner (data office) |
| Who else acts | Data steward: reviews unsure matches and unmerges errors<br>Data engineer: runs the matching pipeline<br>Privacy officer: sets purpose tags and transfer rules<br>Loyalty and digital teams: consume the golden profile |
| Systems touched | Customer data platform, Data lakehouse, PSS reservations, Loyalty system, Data catalogue |
| Technique | Probabilistic record matching (entity resolution): blocking to find candidate pairs, an ML pair classifier, then clustering into one profile. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Record arrives**<br>Near real time | Candidate pairs worth scoring (blocking) | Name in Latin and Arabic script<br>Email and phone (normalised)<br>Date of birth if given<br>Loyalty number on the PNR<br>Source system and consent flags | Which profile it truly belongs to<br>Steward decision on unsure pairs |
| 2 | **Pair scoring**<br>Minutes after arrival | Two records are the same person | Name similarity across scripts<br>Email or phone exact match<br>Same loyalty number<br>Same travel document number (hashed)<br>Shared address<br>Conflicting date of birth | Whether two family members share an email<br>Steward verdict |
| 3 | **Steward review**<br>Within 2 working days | *No model: rule, review or person* | Score and top reasons<br>Records side by side<br>Complaint about a wrong profile | · |
| 4 | **Purpose check**<br>On each downstream use | *No model: rule, review or person* | Consent for marketing or profiling<br>Purpose of the requesting use case<br>Data leaving Qatar or the EU or not | · |
| 5 | **Match quality audit**<br>Every month | *No model: rule, review or person* | False merge rate<br>Missed match rate<br>Profiles per person | · |

## Stage by stage

### 1. Record arrives (Near real time)

- **Who and what:** Data engineer: clean the record and find candidate matches.
- **Systems:** Customer data platform, Data lakehouse.
- **Data in:** New or changed PNR; Loyalty profile changes; Web account sign-ups; Contact centre records.
- **Model:** predicts *Candidate pairs worth scoring (blocking)* with blocking keys and phonetic name match. Output: Short list of candidate profiles.
- **Decision gate:** Any candidate profiles found? ✓ Score the pairs · ✗ Create new profile
- **Writes back:** Customer data platform: candidate pair list.

### 2. Pair scoring (Minutes after arrival)

- **Who and what:** Customer data platform (automatic): score each pair as same person or not.
- **Systems:** Customer data platform.
- **Data in:** Candidate pairs; Field similarity scores; Past steward decisions.
- **Model:** predicts *Two records are the same person* with gradient-boosted pair classifier. Output: Match probability per pair.
- **Decision gate:** Above auto-merge threshold? ✓ Merge into golden profile · ✗ Unsure: steward queue
- **Writes back:** Customer data platform: golden profile id; Match log: score and reasons.

### 3. Steward review (Within 2 working days)

- **Who and what:** Data steward: decide unsure pairs and unmerge errors.
- **Systems:** Customer data platform, Data catalogue.
- **Data in:** Unsure pairs queue; Unmerge requests from support; Pair reasons.
- **Model:** none at this step.
- **Decision gate:** Steward confirms same person? ✓ Merge, label as match · ✗ Keep apart, label no match
- **Writes back:** Customer data platform: merge or split; Training set: steward label.

### 4. Purpose check (On each downstream use)

- **Who and what:** Privacy officer: check purpose and transfer rules before use.
- **Systems:** Customer data platform, Data catalogue.
- **Data in:** Requested use and team; Purpose tags on the profile; Data location rules.
- **Model:** none at this step.
- **Decision gate:** Purpose allowed for this use? ✓ Share the profile fields · ✗ Share without restricted fields
- **Writes back:** Data catalogue: access grant with purpose.

### 5. Match quality audit (Every month)

- **Who and what:** Data steward: sample merges and measure errors.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Random sample of merges and non-merges; Unmerge counts; Complaints about wrong profiles.
- **Model:** none at this step.
- **Decision gate:** False merges under limit? ✓ Keep threshold · ✗ Raise threshold, retrain
- **Writes back:** Model registry: precision and recall by source.

## Human in the loop and fallback

- **Human in the loop:** Stewards decide every unsure pair and can unmerge any profile; privacy officer owns purpose tags and cross-border rules.
- **Fallback:** Deterministic match on loyalty number and verified email only; everything else stays separate.

## KPIs that move

- **Match rate:** 1.6 records per person, down from 3.2 (illustrative)
- **False merge rate:** Under 0.1% of merges (illustrative)
- **Personalisation reach:** +20% of sessions with a profile (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Two people merged: one sees the other's bookings or miles, a privacy breach, wrong offers and a hard unmerge.
- **False negative:** Same person kept as two profiles: weaker personalisation and a split loyalty view, fixable later.
- **Threshold rule:** Auto-merge only at a high score; send the middle band to stewards; never merge on a shared family email alone.

## Guard rails

- Purpose limitation under PDPPL and GDPR
- Cross-border transfer rules for data leaving Qatar or the EU
- Travel document numbers hashed, never shown
- Every merge reversible and logged

## Connected flows

- [Loyalty UC1: Member churn and tier-drop prediction](12-uc1-member-churn-and-tier-drop-prediction.md)
- [Digital UC1: Personalised search and offer ranking](11-uc1-personalised-search-and-offer-ranking.md)
- [Customer support UC4: Voice of customer analytics](08-uc4-voice-of-customer-analytics.md)
- [Data office UC4: Metadata, lineage and catalogue enrichment](13-uc4-metadata-lineage-and-catalogue-enrichment.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
