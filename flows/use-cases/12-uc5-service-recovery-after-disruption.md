# 12 · UC5 Service recovery after disruption

[Flows index](../README.md) · [Loyalty page](../../docs/12-loyalty.md#uc5-service-recovery-after-disruption) · [Interactive explorer](../index.html#12-uc5)

> When a flight is disrupted, rules plus a churn-risk score pick a fair gesture (miles, lounge, upgrade) for each affected member, and GenAI writes the personal message.

![End-to-end swimlane for Service recovery after disruption](../svg/12-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Operations publishes a delay or cancellation event once; loyalty subscribes and runs for every member on the flight. |
| Who owns the decision | Head of customer recovery (loyalty and support) |
| Who else acts | Recovery manager: owns gesture rules and budget<br>Duty manager at the hub: approves gestures on the day<br>Member services agent: handles replies and follow-up<br>Compliance officer: checks consistent treatment rules |
| Systems touched | Disruption event stream, Loyalty system, Messaging platform, LLM gateway |
| Technique | Rules for eligibility and fairness, a churn-risk score to size the gesture, and an LLM that writes the message from the approved gesture only. |
| Maturity, wave, risk | Emerging, Wave 1, Tier 3: customer-facing |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Disruption known**<br>T-6h to T-60m | *No model: rule, review or person* | Predicted delay minutes<br>Connections at risk<br>Member tier and value<br>Disruptions in last 30 days<br>Statutory care owed (EU261 and similar) | Actual arrival time<br>Rebooking outcome<br>Member's reaction |
| 2 | **Gesture on the day**<br>T-120m to off-block | Churn risk lift from this disruption | Churn risk score now<br>Second disruption in 30 days<br>Lounge seats free<br>Upper cabin seats free<br>Gesture budget left today | Final delay<br>Missed connection or not |
| 3 | **After arrival**<br>Arrival to T+24h | Personal message stating only the approved gesture | Actual delay at arrival<br>Missed connection or not<br>Gesture given on the day<br>Approved gesture and miles amount | Complaint or claim to come<br>Next booking |
| 4 | **Recovery outcome**<br>T+30d | *No model: rule, review or person* | NPS of recovered vs standard care<br>Rebooking rate in 30 days<br>Gesture cost per member<br>Gesture rates by member group | · |

## Stage by stage

### 1. Disruption known (T-6h to T-60m)

- **Who and what:** Recovery manager: find affected members and their history.
- **Systems:** Disruption event stream, Loyalty system.
- **Data in:** Delay or cancellation event; Passenger list with member ids; Disruptions suffered this year.
- **Model:** none at this step.
- **Decision gate:** Member affected and eligible? ✓ Queue for gesture choice · ✗ Statutory care only
- **Writes back:** Loyalty system: disruption event on member.

### 2. Gesture on the day (T-120m to off-block)

- **Who and what:** Duty manager at the hub: choose an on-the-day gesture.
- **Systems:** Loyalty system, DCS, Lounge access system.
- **Data in:** Churn risk from loyalty model; Lounge capacity; Upgrade seats available.
- **Model:** predicts *Churn risk lift from this disruption* with classifier on disruption and value. Output: Risk band that sizes the gesture.
- **Decision gate:** Risk high and gesture in budget? ✓ Give lounge or upgrade · ✗ Standard care voucher
- **Writes back:** Lounge system: access granted; DCS: upgrade or care voucher.

### 3. After arrival (Arrival to T+24h)

- **Who and what:** Recovery manager: award miles and send a personal message.
- **Systems:** Loyalty system, LLM gateway, Messaging platform.
- **Data in:** Actual delay and outcome; Gesture already given; Member language and channel.
- **Model:** predicts *Personal message stating only the approved gesture* with LLM drafting from a template and facts. Output: Message plus check that gesture text matches.
- **Decision gate:** Text matches approved gesture? ✓ Send and credit miles · ✗ Send template message
- **Writes back:** Loyalty system: goodwill miles credited; Messaging platform: message sent.

### 4. Recovery outcome (T+30d)

- **Who and what:** Recovery manager: measure NPS and retention against holdout.
- **Systems:** Data lakehouse, Survey tool.
- **Data in:** Survey replies; Bookings after the disruption; Complaints and claims filed.
- **Model:** none at this step.
- **Decision gate:** Fair and paying for itself? ✓ Keep rules and budget · ✗ Adjust rules, review fairness
- **Writes back:** Loyalty system: gesture rule version.

## Human in the loop and fallback

- **Human in the loop:** Duty manager approves gestures on the day; the LLM never chooses a gesture or an amount, it only writes the approved one; compliance reviews treatment by group monthly.
- **Fallback:** Fixed gesture table by tier and delay length, with a standard apology message.

## KPIs that move

- **Member NPS after disruption:** +15 points vs standard care (illustrative)
- **Retention after disruption:** +4 points at 90 days (illustrative)
- **Gesture cost per member:** 1,500 miles average (illustrative)

## Cost of a wrong decision

**False negative is costlier.**

- **False positive:** Gesture to a member who would not have left: some miles and lounge cost, mostly goodwill.
- **False negative:** A gold member stranded twice gets nothing: complaint, social post, the member moves to a rival.
- **Threshold rule:** Second disruption in 30 days always gets a gesture; above that, use churn risk to size it, never to deny statutory care.

## Guard rails

- Statutory care and compensation are never reduced by the model
- Consistent treatment; no differences by protected traits
- LLM writes only the approved gesture and amount
- Service message only, no marketing content added

## Connected flows

- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)
- [Customer support UC5: Proactive disruption messaging and rebooking](08-uc5-proactive-disruption-messaging-and-rebooking.md)
- [Loyalty UC1: Member churn and tier-drop prediction](12-uc1-member-churn-and-tier-drop-prediction.md)
- [Customer support UC3: Complaint and claim triage (EU261 and similar)](08-uc3-complaint-and-claim-triage-eu261-and-similar.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
