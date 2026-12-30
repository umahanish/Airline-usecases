# 12 · UC1 Member churn and tier-drop prediction

[Flows index](../README.md) · [Loyalty page](../../docs/12-loyalty.md#uc1-member-churn-and-tier-drop-prediction) · [Interactive explorer](../index.html#12-uc1)

> Three questions, three targets: who will drop tier at review, who will quietly stop flying, and who a retention offer actually changes. Only the last one decides who gets the offer.

![End-to-end swimlane for Member churn and tier-drop prediction](../svg/12-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Monthly scoring of all elite members, a run 90 days before each member's tier review, and a re-score when a member suffers a disruption. |
| Who owns the decision | Head of loyalty marketing |
| Who else acts | Loyalty marketing manager: owns retention offers and budget<br>Data scientist: builds churn, tier-drop and uplift models<br>Privacy officer: checks marketing consent and profiling rules<br>Finance partner: approves offer cost and miles liability |
| Systems touched | Loyalty system, Customer data platform, Campaign tool, Data lakehouse |
| Technique | Survival or classification models for tier drop and churn, then an uplift (two-model or causal forest) model to pick members an offer actually changes. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Tier review minus 90d**<br>90 days before review | Member drops one or more tiers at review | Points short of tier threshold<br>Days left to review date<br>Flights booked but not flown<br>Earning pace vs same period last year<br>Partner earning this year<br>Years at current tier | Bookings made after today<br>Final points at review date<br>Tier decision at review |
| 2 | **Monthly churn scoring**<br>Every month | No flight or earn activity in next 6 months | Months since last flight<br>Share of trips on home routes falling<br>Disruptions in last 90 days<br>Open or recent complaints<br>App logins and email opens<br>Partner card spend trend | Flights with a rival (never seen)<br>Activity in the next 6 months<br>Response to any offer |
| 3 | **After a disruption**<br>Within 48h of disruption | No new booking in 90 days after disruption | Delay minutes or cancellation<br>Missed connection or not<br>Second disruption in 30 days<br>Recovery gesture already given<br>Tier and lifetime value | Complaint not yet filed<br>Next booking decision |
| 4 | **Offer selection**<br>Weekly campaign run | Lift in retention if offered vs not (uplift) | Risk scores from stages 1 to 3<br>Response in past randomised tests<br>Offer cost in miles or cash<br>Consent for marketing<br>Member value | Response to this offer<br>Retention a year from now |
| 5 | **Outcome review**<br>Every quarter | *No model: rule, review or person* | Retention: treated vs holdout<br>Tier drops avoided<br>Cost per retained member | · |

## Stage by stage

### 1. Tier review minus 90d (90 days before review)

- **Who and what:** Data scientist: score members at risk of dropping a tier.
- **Systems:** Loyalty system, Data lakehouse.
- **Data in:** Tier points and segments to date; Tier thresholds and review date; Forward bookings on hand.
- **Model:** predicts *Member drops one or more tiers at review* with classifier on points gap and pace. Output: Tier-drop probability and points gap.
- **Decision gate:** Likely to drop and gap closable? ✓ Send to uplift check · ✗ No action this cycle
- **Writes back:** Customer data platform: tier-drop risk score.

### 2. Monthly churn scoring (Every month)

- **Who and what:** Data scientist: score quiet defection to a rival.
- **Systems:** Loyalty system, Customer data platform.
- **Data in:** Flight and spend history; App and email engagement; Complaints and disruptions suffered.
- **Model:** predicts *No flight or earn activity in next 6 months* with survival model on activity gaps. Output: Churn hazard and expected months active.
- **Decision gate:** Churn risk and value both high? ✓ Send to uplift check · ✗ Keep in normal journeys
- **Writes back:** Customer data platform: churn risk score.

### 3. After a disruption (Within 48h of disruption)

- **Who and what:** Loyalty marketing manager: re-score churn for members just disrupted.
- **Systems:** Loyalty system, Customer data platform.
- **Data in:** Disruption event from operations; Member trip and delay details; Earlier disruptions this year.
- **Model:** predicts *No new booking in 90 days after disruption* with classifier on disruption history. Output: Post-disruption churn probability.
- **Decision gate:** Recovery flow already ran? ✓ Add to uplift check · ✗ Pass to service recovery
- **Writes back:** Customer data platform: disruption churn score.

### 4. Offer selection (Weekly campaign run)

- **Who and what:** Loyalty marketing manager: pick members an offer actually changes.
- **Systems:** Campaign tool, Loyalty system.
- **Data in:** At-risk lists from stages 1 to 3; Past offer tests with holdouts; Marketing consent flags.
- **Model:** predicts *Lift in retention if offered vs not (uplift)* with uplift model trained on randomised holdouts. Output: Expected retained value per offer cost.
- **Decision gate:** Uplift pays for the offer cost? ✓ Send offer, log treatment · ✗ No offer, keep in holdout pool
- **Writes back:** Loyalty system: offer assigned; Campaign tool: treatment or holdout flag.

### 5. Outcome review (Every quarter)

- **Who and what:** Data scientist: measure retention against the holdout.
- **Systems:** Data lakehouse, Model registry.
- **Data in:** Tier results at review; Activity of treated and holdout members; Offer cost.
- **Model:** none at this step.
- **Decision gate:** Uplift confirmed on holdout? ✓ Keep model and budget · ✗ Retrain, cut offer budget
- **Writes back:** Model registry: uplift by segment.

## Human in the loop and fallback

- **Human in the loop:** Marketing manager approves each campaign list and budget; a random holdout is kept every cycle so uplift can be measured.
- **Fallback:** Rule-based list: members within 20% of tier threshold 90 days out (illustrative) get the standard tier challenge email.

## KPIs that move

- **Top-tier retention:** +3 points vs holdout (illustrative)
- **Revenue per member:** +4% for treated members (illustrative)
- **Offer cost per retained member:** 40% lower than blanket offers (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Offer to a member who would have stayed anyway: miles or cash wasted and members learn to wait for offers.
- **False negative:** No offer to a member it would have kept: a high-value flyer moves to a rival, years of revenue lost.
- **Threshold rule:** Target by uplift, not by churn risk; for top tiers accept more wasted offers, for lower tiers require clear uplift.

## Guard rails

- Marketing consent; GDPR profiling rules for EU members
- No scoring on protected attributes or nationality
- Random holdout kept in every campaign
- Same offer rules for members with the same value and risk

## Connected flows

- [Loyalty UC2: Next best offer for earn and burn](12-uc2-next-best-offer-for-earn-and-burn.md)
- [Loyalty UC5: Service recovery after disruption](12-uc5-service-recovery-after-disruption.md)
- [Data office UC1: Customer 360 and identity resolution](13-uc1-customer-360-and-identity-resolution.md)
- [Customer support UC4: Voice of customer analytics](08-uc4-voice-of-customer-analytics.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
