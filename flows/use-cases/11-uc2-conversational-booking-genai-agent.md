# 11 · UC2 Conversational booking (GenAI agent)

[Flows index](../README.md) · [Digital page](../../docs/11-digital-and-e-commerce.md#uc2-conversational-booking-genai-agent) · [Interactive explorer](../index.html#11-uc2)

> An LLM agent helps customers with complex trips (multi-city, families) by calling the shopping and offer APIs; the price always comes from the offer system, never from the model.

![End-to-end swimlane for Conversational booking (GenAI agent)](../svg/11-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A customer opens the chat on the website or app, or the booking form detects a multi-city or large-family search that is dropping out. |
| Who owns the decision | Head of digital product (conversational channels) |
| Who else acts | Customer: describes the trip and confirms before any payment<br>Digital product owner: owns agent scope, tools and prompts<br>Pricing manager: owns fare rules the agent must quote exactly<br>Contact centre agent: takes over when the agent hands off<br>Legal counsel: checks displayed prices meet consumer law |
| Systems touched | LLM gateway, Shopping and offer APIs, Order management system, Payment gateway |
| Technique | Tool-calling LLM agent on the gateway; prices and fare rules come only from offer API responses, with grounding checks before anything is shown. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 3: customer-facing |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Trip described**<br>T-330d to T-1d | Structured trip request (legs, dates, party, cabin) | Cities and rough dates mentioned<br>Number of adults, children, infants<br>Stated cabin or budget<br>Channel and language | Exact dates and times<br>Prices and availability<br>Whether they will book |
| 2 | **Options offered**<br>T-330d to T-1d | Summary of offers using API prices and rules only | Offer ids, prices and taxes from the API<br>Fare conditions per offer<br>Connection times<br>Seats together for the family or not | Which option the customer picks<br>Price after offer expiry |
| 3 | **Confirm and pay**<br>T-330d to T-1d | *No model: rule, review or person* | Final total from the offer system<br>Fare rules shown in full<br>Customer confirmation click<br>Fraud score from payments | Ticketing result<br>Later changes or refunds |
| 4 | **Handoff or change**<br>T-30d to T-1d | Conversation needs a human (handoff) | Change allowed by fare rule<br>Change fee from offer system<br>Turns without progress<br>Customer asked for a person | Whether the customer accepts the fee |
| 5 | **Quality review**<br>Every week | *No model: rule, review or person* | Price or rule mismatches caught<br>Completion rate for complex trips<br>Complaints about the agent | · |

## Stage by stage

### 1. Trip described (T-330d to T-1d)

- **Who and what:** Customer: customer describes the trip in their own words.
- **Systems:** LLM gateway, Booking channels (web, app).
- **Data in:** Customer messages; Signed-in profile (if any); Route network and airport list.
- **Model:** predicts *Structured trip request (legs, dates, party, cabin)* with LLM extraction with clarifying questions. Output: Filled request with missing fields flagged.
- **Decision gate:** Trip request complete? ✓ Call shopping API · ✗ Ask a clarifying question
- **Writes back:** Conversation log: structured request.

### 2. Options offered (T-330d to T-1d)

- **Who and what:** LLM agent: search and explain two or three options.
- **Systems:** Shopping and offer APIs, LLM gateway.
- **Data in:** Offer API responses with prices; Fare rules and baggage allowances; Seat availability for the party.
- **Model:** predicts *Summary of offers using API prices and rules only* with LLM summary with grounding check. Output: Every price and rule traced to an offer id.
- **Decision gate:** Every price matches the offer? ✓ Show options with offer ids · ✗ Show plain offer table instead
- **Writes back:** Order management: offers held for the session.

### 3. Confirm and pay (T-330d to T-1d)

- **Who and what:** Customer: customer reviews total and confirms payment.
- **Systems:** Order management system, Payment gateway.
- **Data in:** Selected offer re-priced; Passenger names and documents; Payment fraud score.
- **Model:** none at this step.
- **Decision gate:** Customer confirmed this total? ✓ Create order and take payment · ✗ Hold offer, no payment
- **Writes back:** Order management: order and ticket; PSS: PNR created.

### 4. Handoff or change (T-30d to T-1d)

- **Who and what:** Contact centre agent: changes, or handoff when the agent is unsure.
- **Systems:** Order management system, Contact centre platform.
- **Data in:** Change request in chat; Order and fare rules; Agent confidence and turn count.
- **Model:** predicts *Conversation needs a human (handoff)* with classifier on conversation signals. Output: Handoff probability per turn.
- **Decision gate:** Agent can finish this safely? ✓ Agent offers priced change · ✗ Hand off with full transcript
- **Writes back:** Contact centre: case with transcript; Order management: change order.

### 5. Quality review (Every week)

- **Who and what:** Digital product owner: review sample chats and accuracy checks.
- **Systems:** LLM evaluation suite, Data lakehouse.
- **Data in:** Sampled conversations; Grounding check failures; Completion and handoff rates.
- **Model:** none at this step.
- **Decision gate:** Zero unverified prices shown? ✓ Keep agent version · ✗ Roll back prompt or model
- **Writes back:** LLM gateway: approved prompt and model version.

## Human in the loop and fallback

- **Human in the loop:** The customer confirms every payment; a contact centre agent takes over on request or low confidence; product owner approves each prompt and model version.
- **Fallback:** Standard multi-city booking form with a call-back request to the contact centre.

## KPIs that move

- **Completion rate, complex itineraries:** 41% vs 28% on the form (illustrative)
- **Price or rule mismatches shown:** 0 per 10,000 chats (illustrative)
- **Handoff rate to a person:** 12% of chats (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Agent quotes a wrong price or fare rule and the customer books on it: consumer law breach, refund or honour cost, trust lost.
- **False negative:** Agent hands off or falls back when it could have finished: higher contact centre cost, slower booking.
- **Threshold rule:** Show nothing the grounding check cannot trace to an offer id; when in doubt fall back to the plain offer table.

## Guard rails

- Price always from the offer system, never from the model
- No payment without the customer's explicit confirmation
- Disclose that the customer is talking to an AI
- Consumer law on displayed prices and full fare rules

## Connected flows

- [Digital UC1: Personalised search and offer ranking](11-uc1-personalised-search-and-offer-ranking.md)
- [Commercial UC2: Continuous and dynamic pricing](05-uc2-continuous-and-dynamic-pricing.md)
- [Finance UC1: Payment fraud detection](07-uc1-payment-fraud-detection.md)
- [Customer support UC1: Virtual agent for self-service (GenAI with tools)](08-uc1-virtual-agent-for-self-service-genai-with-tools.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
