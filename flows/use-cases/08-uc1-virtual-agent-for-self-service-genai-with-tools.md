# 08 · UC1 Virtual agent for self-service (GenAI with tools)

[Flows index](../README.md) · [Customer support page](../../docs/08-customer-support.md#uc1-virtual-agent-for-self-service-genai-with-tools) · [Interactive explorer](../index.html#08-uc1)

> Answer and fix simple requests in chat and app with a grounded LLM agent; the questions, the context and the tools it may call change from booking to after arrival.

![End-to-end swimlane for Virtual agent for self-service (GenAI with tools)](../svg/08-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A passenger opens chat, app or messaging and asks about a booking, a change, a refund, a flight or a bag. |
| Who owns the decision | Head of customer support |
| Who else acts | Passenger: asks and confirms in the chat<br>Virtual agent: classifies, retrieves policy, calls read tools<br>Human agent: takes every handover with the full context<br>Claims reviewer: approves or rejects claims the agent opened<br>Knowledge owner: keeps policy sections and revision dates current |
| Systems touched | Contact-centre platform, LLM gateway, PSS reservations, Claims queue, CRM |
| Technique | LLM agent through the gateway: small tier for intent, retrieval over dated policy sections, large tier for cited answers, read tools open, write tools create work for a person. |
| Maturity, wave, risk | Proven, Wave 1, Tier 3: customer-facing |
| Clock | Minutes from scheduled departure |
| Runs in this repo | [Virtual agent and claim triage](../../infrastructure/labs/lab-5-genai-agent.md) in the [infrastructure](../../infrastructure/README.md) platform |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Manage booking**<br>T-330d to T-24h | Intent and entities (change, refund, other) | Booking reference and ticket status<br>Fare family and change conditions<br>Payment and refund history<br>Policy revision in force<br>Channel and language | Check-in status<br>Operational delay or cancellation<br>Bags actually checked |
| 2 | **Day of travel**<br>T-24h to off-block | Grounded answer with policy citation | Live status from the delay service, not the model<br>Checked in, seat and bag allowance<br>Policy sections retrieved with revision<br>Earlier contacts on this booking | Actual departure time<br>Bags loaded or left behind |
| 3 | **After arrival**<br>Arrival to T+30d | Claim type and complete claim record | Bag tag and last scan<br>Irregularity report if filed<br>Ticket and route<br>Baggage policy revision | Reviewer decision<br>Repair or replacement cost |
| 4 | **Quality review**<br>T+1d to T+30d | *No model: rule, review or person* | Resolved without a repeat contact<br>Handover reason<br>Grounding failures | · |

## Stage by stage

### 1. Manage booking (T-330d to T-24h)

- **Who and what:** Virtual agent: change or refund request, identity checked.
- **Systems:** LLM gateway, PSS reservations, Policy knowledge base.
- **Data in:** Chat message; Booking record (read tool); Fare rules; Identity check result.
- **Model:** predicts *Intent and entities (change, refund, other)* with small-tier LLM classifier through the gateway. Output: Intent with confidence and booking reference found.
- **Decision gate:** Identity verified, intent clear? ✓ Quote change from fare rules · ✗ Hand to human agent
- **Writes back:** CRM: contact with intent and outcome.

### 2. Day of travel (T-24h to off-block)

- **Who and what:** Virtual agent: status, bags and documents questions.
- **Systems:** LLM gateway, Delay service, DCS.
- **Data in:** Live flight status (read tool); Check-in record; Retrieved policy sections.
- **Model:** predicts *Grounded answer with policy citation* with large-tier LLM over retrieved sections. Output: Answer plus cited section id and grounding check.
- **Decision gate:** Cites a section it was given? ✓ Send answer with citation · ✗ Hand to human agent
- **Writes back:** CRM: contact with sources used.

### 3. After arrival (Arrival to T+30d)

- **Who and what:** Claims reviewer: damaged or delayed bag, claim opened.
- **Systems:** Claims queue, Baggage tracing system, LLM gateway.
- **Data in:** Bag tag and trace record; Passenger description and photos; Baggage policy section.
- **Model:** predicts *Claim type and complete claim record* with small-tier LLM classifier and extractor. Output: Claim type with missing fields listed.
- **Decision gate:** Write tool: person approves? ✓ Open claim, pending review · ✗ Hand to human agent
- **Writes back:** Claims queue: claim with status pending review; CRM: case with summary.

### 4. Quality review (T+1d to T+30d)

- **Who and what:** Conversation designer: check resolved journeys and repeat contacts.
- **Systems:** Data lakehouse, Evaluation set.
- **Data in:** Conversation outcomes; Repeat contacts within 7 days; Handover reasons.
- **Model:** none at this step.
- **Decision gate:** Journey resolved first time? ✓ Keep prompt and model version · ✗ Add to eval set, fix prompt
- **Writes back:** Evaluation set: failed conversations added.

## Human in the loop and fallback

- **Human in the loop:** Write tools only create work: a person approves every claim, refund outside fare rules and compensation; any unsure or ungrounded answer goes to a human agent with the context.
- **Fallback:** Contact-centre queue with human agents and the static FAQ; flight status shown straight from the delay service.

## KPIs that move

- **Resolved journeys (no repeat in 7 days):** 71% of chats (illustrative)
- **Containment:** 80% without a human (illustrative)
- **Cost per contact:** -35% vs voice (illustrative)
- **CSAT:** 4.3 out of 5 (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Agent answers when it should hand over: a wrong policy promise that can be binding, a refund owed or a lost customer.
- **False negative:** Agent hands over a simple request it could answer: longer queue and a higher cost per contact.
- **Threshold rule:** Answer only with a cited section it was given; anything on refunds or compensation outside fare rules goes to a person.

## Guard rails

- Identity check before any change
- No refund or compensation promise outside fare rules
- PDPPL and GDPR retention limits on transcripts
- Tell the passenger they are talking to an AI

## Connected flows

- [Customer support UC2: Agent assist for human agents](08-uc2-agent-assist-for-human-agents.md)
- [Customer support UC3: Complaint and claim triage (EU261 and similar)](08-uc3-complaint-and-claim-triage-eu261-and-similar.md)
- [Digital UC2: Conversational booking (GenAI agent)](11-uc2-conversational-booking-genai-agent.md)
- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
