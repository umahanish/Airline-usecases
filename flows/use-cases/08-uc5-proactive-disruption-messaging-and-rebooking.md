# 08 · UC5 Proactive disruption messaging and rebooking

[Flows index](../README.md) · [Customer support page](../../docs/08-customer-support.md#uc5-proactive-disruption-messaging-and-rebooking) · [Interactive explorer](../index.html#08-uc5)

> Tell disrupted passengers before they reach the gate, offer rebooking options from the recovery optimiser, and follow up on care and rights, from T-6h to T+24h.

![End-to-end swimlane for Proactive disruption messaging and rebooking](../svg/08-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Operations publishes a delay or cancellation event once; the early warning from the delay model starts the watch. |
| Who owns the decision | Disruption desk manager |
| Who else acts | Operations controller: publishes the delay or cancellation<br>Disruption desk agent: handles passengers who do not accept<br>Passenger: picks an option in the app or messaging<br>Legal counsel: owns the entitlement wording |
| Systems touched | Disruption event stream, Recovery optimiser, PSS reservations, Messaging platform, CRM |
| Technique | Event-driven agent: reads the published event, takes ranked options from the recovery optimiser, sends them by the passenger's chosen channel and reads the reply. |
| Maturity, wave, risk | Emerging, Wave 1, Tier 3: customer-facing |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Early warning**<br>T-6h to T-3h | Departure delay over 2 hours (read from ops) | Predicted delay and probability<br>Inbound aircraft status<br>Passengers and connections on board<br>Contact preferences and consent | Ops decision to delay or cancel<br>New departure time |
| 2 | **Disruption published**<br>T-3h to T-60m | Ranked re-accommodation options per booking | New departure time or cancellation<br>Onward connection and minimum connect time<br>Seats free on alternatives<br>Fare, cabin and tier<br>Contact channel and language | Which option the passenger picks<br>Who reaches the airport anyway |
| 3 | **Passenger replies**<br>T-60m to T+2h | Intent of the reply (accept, refund, other) | Reply text<br>Options still held<br>Refund and rebooking rules<br>Time left before hold expires | Whether the new flight also slips |
| 4 | **Care and rights**<br>T+2h to T+24h | Care message that matches legal entitlement | Actual delay length<br>Cause code<br>Route and departure country<br>Care already given | Whether the passenger claims |
| 5 | **Review**<br>T+1d to T+30d | *No model: rule, review or person* | Inbound contacts per disrupted passenger<br>Offer acceptance<br>Complaints on message wording | · |

## Stage by stage

### 1. Early warning (T-6h to T-3h)

- **Who and what:** Disruption desk agent: delay model flags risk, desk watches.
- **Systems:** Delay service, Disruption event stream.
- **Data in:** Delay prediction for the flight; Inbound aircraft position; Weather and slot messages.
- **Model:** predicts *Departure delay over 2 hours (read from ops)* with ops delay model, read only. Output: Probability, for example 0.7.
- **Decision gate:** Ops published the delay? ✓ Send heads-up, no rebooking yet · ✗ No message, keep watching
- **Writes back:** CRM: watch flag on affected bookings.

### 2. Disruption published (T-3h to T-60m)

- **Who and what:** Recovery optimiser: rank rebooking options per passenger.
- **Systems:** Recovery optimiser, PSS reservations, Messaging platform.
- **Data in:** Published delay or cancellation; Seats on alternative flights; Onward connections.
- **Model:** predicts *Ranked re-accommodation options per booking* with recovery optimiser + misconnect model. Output: Top 3 options with arrival time.
- **Decision gate:** Options within entitlement? ✓ Send rebooking offer · ✗ Hand to human agent
- **Writes back:** Messaging platform: offer per passenger; PSS: seats held on alternatives.

### 3. Passenger replies (T-60m to T+2h)

- **Who and what:** Passenger: accept, ask a question or ask for a refund.
- **Systems:** Messaging platform, LLM gateway, PSS reservations.
- **Data in:** Passenger reply; Held options; Policy sections.
- **Model:** predicts *Intent of the reply (accept, refund, other)* with small-tier LLM classifier. Output: Intent and chosen option.
- **Decision gate:** Accepted an offered option? ✓ Rebook PNR, reissue ticket · ✗ Hand to human agent
- **Writes back:** PSS: rebooked PNR; DCS: new boarding pass.

### 4. Care and rights (T+2h to T+24h)

- **Who and what:** Disruption desk agent: meal, hotel and claim information sent.
- **Systems:** Messaging platform, Eligibility rules engine, CRM.
- **Data in:** Actual delay; Cause code; Rules for care and compensation.
- **Model:** predicts *Care message that matches legal entitlement* with LLM fills an approved legal template. Output: Message checked against the rule outcome.
- **Decision gate:** Message matches entitlement? ✓ Send care and claim info · ✗ Send legal template only
- **Writes back:** CRM: disruption case per booking.

### 5. Review (T+1d to T+30d)

- **Who and what:** Disruption desk manager: measure inbound contacts per disrupted pax.
- **Systems:** Data lakehouse.
- **Data in:** Contacts during disruption; Offers sent and accepted.
- **Model:** none at this step.
- **Decision gate:** Contacts below control flights? ✓ Widen to more routes · ✗ Fix options or wording
- **Writes back:** Messaging platform: route rollout list.

## Human in the loop and fallback

- **Human in the loop:** Operations alone decides the delay; rebooking runs only when the passenger accepts an option inside entitlement rules, every other reply goes to the disruption desk.
- **Fallback:** Standard disruption SMS from the PSS and rebooking at the transfer desk or call centre.

## KPIs that move

- **Inbound contacts per disrupted pax:** 0.4, was 1.1 (illustrative)
- **Self-rebooked before the airport:** 55% of offers (illustrative)
- **Time from event to message:** Under 10 minutes (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Message a delay that ops never confirms: passengers rebook or stay home and a full flight leaves with empty seats.
- **False negative:** Message too late: passengers learn at the gate, transfer desks overflow, complaints and missed connections.
- **Threshold rule:** Send rebooking only on a published ops event, never on a prediction alone; a heads-up may go on the prediction.

## Guard rails

- Messages match legal entitlement
- Contact only on consented channels
- No rebooking without the passenger's choice

## Connected flows

- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)
- [Operations UC2: Disruption recovery optimisation](01-uc2-disruption-recovery-optimisation.md)
- [Customer support UC1: Virtual agent for self-service (GenAI with tools)](08-uc1-virtual-agent-for-self-service-genai-with-tools.md)
- [Customer support UC3: Complaint and claim triage (EU261 and similar)](08-uc3-complaint-and-claim-triage-eu261-and-similar.md)
- [Loyalty UC5: Service recovery after disruption](12-uc5-service-recovery-after-disruption.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
