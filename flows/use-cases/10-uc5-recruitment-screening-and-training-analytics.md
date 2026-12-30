# 10 · UC5 Recruitment screening and training analytics

[Flows index](../README.md) · [Corporate page](../../docs/10-corporate.md#uc5-recruitment-screening-and-training-analytics) · [Interactive explorer](../index.html#10-uc5)

> Rank applications against published criteria for a recruiter to review, keep a person on every hiring decision, and spot trainees who need support early; governance comes first.

![End-to-end swimlane for Recruitment screening and training analytics](../svg/10-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A recruitment campaign opens (cabin crew, ground, pilots); a training course starts. |
| Who owns the decision | Head of talent acquisition |
| Who else acts | Recruiter: reviews every rank and decides who moves on<br>Assessment panel: makes the hiring decision<br>Model risk review board: approves go-live after bias tests<br>Instructor: decides support for trainees<br>Candidate: is told AI was used and can appeal |
| Systems touched | Applicant tracking system, Assessment platform, Training records system, Model registry |
| Technique | Matching and ranking models on job-relevant criteria only, with bias testing and logging; training analytics on course results. |
| Maturity, wave, risk | Emerging, Wave 3, Tier 2: people decisions or EU AI Act high-risk |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Governance first**<br>Before go-live | *No model: rule, review or person* | Selection rates by group on test data<br>Features used and excluded<br>Logging and appeal design | Live campaign outcomes |
| 2 | **Application screen**<br>Campaign weeks 1 to 4 | Fit to the role's published criteria (rank only) | Stated qualifications and licences<br>Language test score<br>Availability and base preference<br>Minimum published criteria met | Interview and assessment results<br>Background and medical checks |
| 3 | **Assessment and offer**<br>Campaign weeks 4 to 8 | *No model: rule, review or person* | Assessment and interview results<br>Recruiter notes<br>Screen rank (advisory) | Training outcome<br>Performance in the job |
| 4 | **Training analytics**<br>Course weeks | Trainee at risk of failing the final check | Test scores so far<br>Simulator session grades<br>Repeat sessions needed<br>Attendance | Final check result |
| 5 | **Fairness audit**<br>Every quarter | *No model: rule, review or person* | Selection rate ratio by group<br>Appeals upheld<br>Pass rates by intake | · |

## Stage by stage

### 1. Governance first (Before go-live)

- **Who and what:** Model risk review board: bias audit, notice and appeal route agreed.
- **Systems:** Model registry.
- **Data in:** Past campaign outcomes; Bias test results by group; Candidate notice text.
- **Model:** none at this step.
- **Decision gate:** Bias audit passed? ✓ Board approves go-live · ✗ Fix the model, no launch
- **Writes back:** Model registry: approval with named approver.

### 2. Application screen (Campaign weeks 1 to 4)

- **Who and what:** Recruiter: rank applications for recruiter review.
- **Systems:** Applicant tracking system.
- **Data in:** Application form; Certificates and licences; Language test scores.
- **Model:** predicts *Fit to the role's published criteria (rank only)* with matching model, no protected attributes. Output: Rank with reasons per criterion.
- **Decision gate:** Meets published minimums? ✓ Recruiter reviews for interview · ✗ Recruiter checks before reject
- **Writes back:** Applicant tracking: rank with reasons.

### 3. Assessment and offer (Campaign weeks 4 to 8)

- **Who and what:** Assessment panel: panel decides, candidate told AI was used.
- **Systems:** Assessment platform, Applicant tracking system.
- **Data in:** Assessment day results; Interview notes; Screen rank and reasons.
- **Model:** none at this step.
- **Decision gate:** Panel decides to offer? ✓ Offer, with AI-use notice · ✗ Decline, with appeal route
- **Writes back:** Applicant tracking: decision and reviewer name.

### 4. Training analytics (Course weeks)

- **Who and what:** Instructor: spot trainees who need extra support.
- **Systems:** Training records system.
- **Data in:** Ground school test results; Simulator or practical scores; Instructor grades.
- **Model:** predicts *Trainee at risk of failing the final check* with classifier on course results to date. Output: Risk band with the weak areas.
- **Decision gate:** Risk above support threshold? ✓ Instructor offers extra support · ✗ Normal syllabus
- **Writes back:** Training records: support plan.

### 5. Fairness audit (Every quarter)

- **Who and what:** Model risk review board: check selection rates and appeals.
- **Systems:** Model registry, Applicant tracking system.
- **Data in:** Selection rates by group; Appeals and outcomes; Training pass rates.
- **Model:** none at this step.
- **Decision gate:** Selection ratios in band? ✓ Keep the model · ✗ Pause the model, review
- **Writes back:** Model registry: fairness audit result.

## Human in the loop and fallback

- **Human in the loop:** Tier 2, EU AI Act high-risk: a recruiter reviews every rank, the panel makes every hiring decision, and no candidate is rejected or trainee removed by a model.
- **Fallback:** Recruiters screen against the published criteria by hand; instructors use normal progress reviews.

## KPIs that move

- **Time to hire:** 35 days, was 60 (illustrative)
- **Selection rate ratio by group:** Above 0.8 for every group (illustrative)
- **Training pass rate:** +5 points (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Rank an unsuitable candidate high: panel time spent, caught at assessment.
- **False negative:** Rank a good candidate low: unfair rejection, discrimination risk, a legal claim and lost talent.
- **Threshold rule:** No automatic rejection: a recruiter checks every low rank, and the model pauses if any group's ratio drops below 0.8.

## Guard rails

- EU AI Act Annex III high-risk (Tier 2), treated so everywhere
- Bias testing before go-live and every quarter
- Human decision, candidate notice and appeal route
- No protected attributes or close proxies

## Connected flows

- [Corporate UC4: HR knowledge assistant and policy search](10-uc4-hr-knowledge-assistant-and-policy-search.md)
- [Crew UC1: Pairing and rostering optimisation](09-uc1-pairing-and-rostering-optimisation.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
