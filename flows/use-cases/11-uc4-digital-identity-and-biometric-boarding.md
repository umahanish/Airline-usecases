# 11 · UC4 Digital identity and biometric boarding

[Flows index](../README.md) · [Digital page](../../docs/11-digital-and-e-commerce.md#uc4-digital-identity-and-biometric-boarding) · [Interactive explorer](../index.html#11-uc4)

> Match a consenting passenger's live face to their verified travel document so bag drop and boarding need no paper check, inside the airport and border authority programme.

![End-to-end swimlane for Digital identity and biometric boarding](../svg/11-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A passenger opts in during online check-in or at a kiosk; the gate camera then matches them at boarding from T-45m to T-15m. |
| Who owns the decision | Head of airport customer experience (with the airport operator) |
| Who else acts | Passenger: gives or refuses consent, can use the manual lane<br>Gate agent: boards, checks documents on any non-match<br>Data protection officer: owns consent, retention and DPIA<br>Airport operator: runs cameras under its own programme<br>Border authority: sets document checks and watchlist rules |
| Systems touched | Digital identity service, DCS (departure control), Airport biometric platform, Mobile app |
| Technique | One-to-one face matching of live capture against the passport chip photo; no one-to-many search of a passenger database by the airline. |
| Maturity, wave, risk | Emerging, Wave 3, Tier 2: people decisions or EU AI Act high-risk |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Enrolment and consent**<br>T-72h to T-3h | Selfie and chip photo are the same person | Consent given for this journey<br>Chip signature valid<br>Selfie quality and liveness score<br>Document expiry vs travel date | Face at the airport (lighting, glasses)<br>Whether they reach the gate |
| 2 | **Bag drop**<br>T-3h to T-60m | Live face matches the enrolled token | Enrolled template for this token<br>Capture quality at kiosk<br>Bags allowed by fare | Boarding gate attendance<br>Final boarded count |
| 3 | **Biometric boarding**<br>T-45m to T-15m | Live face matches a passenger on this flight | Enrolled template for this flight only<br>Capture quality and pose<br>Passenger on this flight's list<br>Seat and boarding group | Door close time<br>Last passengers to arrive |
| 4 | **Template deletion**<br>Off-block to T+24h | *No model: rule, review or person* | Tokens for this flight<br>Deletion confirmed per system | · |
| 5 | **Accuracy and fairness**<br>Every month | *No model: rule, review or person* | False non-match rate by group<br>False match rate on test set<br>Share using manual lane | · |

## Stage by stage

### 1. Enrolment and consent (T-72h to T-3h)

- **Who and what:** Passenger: opt in, read chip, take a selfie.
- **Systems:** Mobile app, Digital identity service.
- **Data in:** Explicit consent record; Passport chip photo and data; Live selfie with liveness check.
- **Model:** predicts *Selfie and chip photo are the same person* with one-to-one face match with liveness check. Output: Match score against a set threshold.
- **Decision gate:** Match and liveness both pass? ✓ Create journey token · ✗ Manual check at airport
- **Writes back:** Digital identity: journey token, expires after flight; DCS: biometric-enrolled flag.

### 2. Bag drop (T-3h to T-60m)

- **Who and what:** Bag drop kiosk: face match at self bag drop.
- **Systems:** Airport biometric platform, DCS, BRS (baggage reconciliation).
- **Data in:** Live capture at kiosk; Journey token; Bag tag and weight.
- **Model:** predicts *Live face matches the enrolled token* with one-to-one face match. Output: Match score against the kiosk threshold.
- **Decision gate:** Face match above threshold? ✓ Accept bag, print tag · ✗ Send to staffed desk
- **Writes back:** DCS: bag accepted for passenger; BRS: bag tag linked to passenger.

### 3. Biometric boarding (T-45m to T-15m)

- **Who and what:** Gate agent: face match at the boarding gate.
- **Systems:** Airport biometric platform, DCS gate.
- **Data in:** Live capture at the gate camera; Boarding list with enrolled tokens; Last-minute seat changes.
- **Model:** predicts *Live face matches a passenger on this flight* with one-to-one match against this flight's tokens. Output: Match score plus matched seat.
- **Decision gate:** Match above gate threshold? ✓ Open gate, mark boarded · ✗ Agent checks passport by hand
- **Writes back:** DCS: boarded status; Boarding log: method (face or manual).

### 4. Template deletion (Off-block to T+24h)

- **Who and what:** Data protection officer: delete templates and images after flight.
- **Systems:** Digital identity service, Airport biometric platform.
- **Data in:** Flight closed event; Retention policy; Deletion confirmations.
- **Model:** none at this step.
- **Decision gate:** All templates deleted in time? ✓ Log deletion proof · ✗ Raise privacy incident
- **Writes back:** Privacy log: deletion proof per flight.

### 5. Accuracy and fairness (Every month)

- **Who and what:** Data protection officer: review match errors by group.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Non-match and manual check counts; Error rates by age band and skin tone test set; Passenger complaints.
- **Model:** none at this step.
- **Decision gate:** Error gaps inside agreed band? ✓ Keep threshold and model · ✗ Pause lane, retest vendor model
- **Writes back:** Model registry: fairness test results.

## Human in the loop and fallback

- **Human in the loop:** Consent is asked every journey and can be withdrawn; a staffed manual lane is always open; the gate agent checks the passport on every non-match.
- **Fallback:** Manual document and boarding pass check at the gate and bag drop.

## KPIs that move

- **Boarding time, widebody:** -10 minutes per flight (illustrative)
- **False non-match rate:** Under 2% sent to manual (illustrative)
- **Opt-in rate:** 35% of eligible passengers (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** False match: the wrong person boards on someone else's identity, a security and border breach.
- **False negative:** False non-match: a genuine passenger is sent to the manual lane, a short delay at the gate.
- **Threshold rule:** Set the match threshold for a very low false match rate and accept more manual checks; a manual lane is always open.

## Guard rails

- Explicit consent every journey and a manual lane always open
- One-to-one verification only, no watchlist search by the airline
- Templates deleted within 24 hours of departure (illustrative)
- GDPR special category data; PDPPL; DPIA before go-live

## Connected flows

- [Ground UC4: Passenger flow and queue forecasting](02-uc4-passenger-flow-and-queue-forecasting.md)
- [Commercial UC3: No-show and overbooking model](05-uc3-no-show-and-overbooking-model.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
