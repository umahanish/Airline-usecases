# 08 · UC3 Complaint and claim triage (EU261 and similar)

[Flows index](../README.md) · [Customer support page](../../docs/08-customer-support.md#uc3-complaint-and-claim-triage-eu261-and-similar) · [Interactive explorer](../index.html#08-uc3)

> Fix the delay facts once after the flight, classify each claim as it arrives, let a rules engine decide eligibility and have the LLM draft a reply that a person approves.

![End-to-end swimlane for Complaint and claim triage (EU261 and similar)](../svg/08-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A disrupted flight closes in operations, then claims arrive by web form, email or the virtual agent over the following weeks. |
| Who owns the decision | Customer relations manager |
| Who else acts | Operations controller: confirms delay length and cause code<br>Claims handler: approves payouts and replies<br>Legal counsel: owns the eligibility rules per passenger-rights law<br>Finance: pays approved compensation |
| Systems touched | Claims queue, Eligibility rules engine, Operations delay records, PSS reservations, Payments |
| Technique | NLP classification of claim type, a rules engine for eligibility (delay, cause, distance, law), and an LLM that drafts the reply to match the rule outcome. |
| Maturity, wave, risk | Proven, Wave 1, Tier 3: customer-facing |
| Clock | Minutes from scheduled departure |
| Runs in this repo | [Virtual agent and claim triage](../../infrastructure/labs/lab-5-genai-agent.md) in the [infrastructure](../../infrastructure/README.md) platform |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Disruption closed**<br>Off-block to T+24h | *No model: rule, review or person* | Arrival delay in minutes<br>Cause code (in or out of airline control)<br>Route distance and departure country<br>Who flew and who was rebooked | Who will claim<br>Claim text and extra costs |
| 2 | **Claim received**<br>T+1d to T+90d | Claim type (delay, cancel, bag, refund, other) | Claim text<br>Booking and flight matched<br>Locked entitlement from stage 1<br>Receipts attached or not | Handler decision<br>Payment outcome |
| 3 | **Decision and reply**<br>T+2d to T+90d | Draft reply matching the rule outcome | Eligible or not, by rule<br>Amount by distance band<br>Expenses claimed vs allowed<br>Policy revision in force | Whether the passenger appeals |
| 4 | **Audit**<br>T+30d to T+180d | *No model: rule, review or person* | Overturned denials<br>Time to resolve<br>Classifier errors | · |

## Stage by stage

### 1. Disruption closed (Off-block to T+24h)

- **Who and what:** Operations controller: delay facts and cause code frozen.
- **Systems:** Operations delay records, Eligibility rules engine.
- **Data in:** Actual arrival time; Delay cause codes; Passenger list on the flight.
- **Model:** none at this step.
- **Decision gate:** Cause code confirmed by ops? ✓ Lock entitlement per passenger · ✗ Hold claims until confirmed
- **Writes back:** Rules engine: entitlement per passenger.

### 2. Claim received (T+1d to T+90d)

- **Who and what:** Claims handler: classify claim and match it to the booking.
- **Systems:** Claims queue, LLM gateway, PSS reservations.
- **Data in:** Claim text and receipts; Booking reference; Earlier contacts on the booking.
- **Model:** predicts *Claim type (delay, cancel, bag, refund, other)* with small-tier LLM classifier + extraction. Output: Claim type with confidence and fields found.
- **Decision gate:** Classified with high confidence? ✓ Send to eligibility rules · ✗ Manual triage queue
- **Writes back:** Claims queue: claim with type, status pending review.

### 3. Decision and reply (T+2d to T+90d)

- **Who and what:** Claims handler: rules decide, LLM drafts, person approves.
- **Systems:** Eligibility rules engine, Claims queue, Payments.
- **Data in:** Rule outcome and amount; Reply templates by law; Policy sections.
- **Model:** predicts *Draft reply matching the rule outcome* with large-tier LLM with cited rule and policy. Output: Draft with cited rule, checked against outcome.
- **Decision gate:** Handler approves the payout? ✓ Pay and send the reply · ✗ Handler edits or rejects
- **Writes back:** Payments: approved compensation; CRM: case closed with reply.

### 4. Audit (T+30d to T+180d)

- **Who and what:** Customer relations manager: sample denials and appeals for errors.
- **Systems:** Data lakehouse, Claims queue.
- **Data in:** Decisions and appeals; Regulator and enforcement complaints.
- **Model:** none at this step.
- **Decision gate:** Wrong-denial rate under limit? ✓ Keep rules and model · ✗ Fix rules, retrain classifier
- **Writes back:** Model registry: classifier accuracy by claim type.

## Human in the loop and fallback

- **Human in the loop:** The rules engine decides eligibility, never the LLM; a claims handler approves every payout and every denial before the reply goes.
- **Fallback:** Claims go to the manual queue in date order and handlers apply the rule tables by hand.

## KPIs that move

- **Time to resolve a claim:** 6 days, was 21 (illustrative)
- **Compensation paid correctly:** 99% on audit sample (illustrative)
- **Overturned denials:** Under 2% of denials (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Pay a claim that is not owed: money lost, small per claim but it adds up.
- **False negative:** Deny a claim that is owed: enforcement fines, a court case and a public complaint.
- **Threshold rule:** Doubtful claims go to a person, never auto-deny; the LLM may draft a denial only when the rule engine says not eligible.

## Guard rails

- EU261 and other passenger-rights laws are rules, not ML
- No denial without a person
- Cause code comes from operations, not the model

## Connected flows

- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)
- [Customer support UC1: Virtual agent for self-service (GenAI with tools)](08-uc1-virtual-agent-for-self-service-genai-with-tools.md)
- [Customer support UC4: Voice of customer analytics](08-uc4-voice-of-customer-analytics.md)
- [Loyalty UC5: Service recovery after disruption](12-uc5-service-recovery-after-disruption.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
