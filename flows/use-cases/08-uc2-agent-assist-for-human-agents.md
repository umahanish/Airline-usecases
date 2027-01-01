# 08 · UC2 Agent assist for human agents

[Flows index](../README.md) · [Customer support page](../../docs/08-customer-support.md#uc2-agent-assist-for-human-agents) · [Interactive explorer](../index.html#08-uc2)

> Listen to the live call or chat, find the booking, suggest the next answer from the knowledge base and write the after-call summary, so the human agent answers faster and the same way every time.

![End-to-end swimlane for Agent assist for human agents](../svg/08-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A call or chat reaches a human agent, either direct or as a handover from the virtual agent. |
| Who owns the decision | Contact centre operations manager |
| Who else acts | Human agent: talks to the customer, accepts or ignores suggestions<br>Team leader: coaches from summaries, never from emotion scores<br>Knowledge owner: fixes articles the suggestions show are missing<br>Privacy officer: sets recording consent and retention |
| Systems touched | Contact-centre platform, PSS reservations, Knowledge base, CRM |
| Technique | Streaming speech to text, intent detection, retrieval of suggested answers from the knowledge base, and an LLM after-call summary. |
| Maturity, wave, risk | Proven, Wave 1, Tier 3: customer-facing |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Contact connects**<br>First 30 seconds | Contact reason (intent) from first words | Booking matched to caller<br>Menu choice and handover reason<br>Open cases on this booking<br>Recent disruption on the flight | Full conversation<br>Real reason for the contact<br>Outcome |
| 2 | **Live conversation**<br>During the contact | Next answer with article citation | Transcript so far<br>Booking, fare and ticket status<br>Article revision in force<br>Steps the agent already took | Final resolution<br>Whether the customer calls again |
| 3 | **Wrap-up**<br>After the contact | Case summary with reason, actions and promises | Full transcript<br>Changes made to the booking<br>Promises made to the customer | Repeat contact in 7 days |
| 4 | **Weekly review**<br>Every week | *No model: rule, review or person* | Acceptance rate by intent<br>Repeat contacts by intent<br>Articles never suggested | · |

## Stage by stage

### 1. Contact connects (First 30 seconds)

- **Who and what:** Human agent: consent played, booking found, intent guessed.
- **Systems:** Contact-centre platform, PSS reservations.
- **Data in:** Caller number or chat login; Menu choice; Virtual agent handover notes.
- **Model:** predicts *Contact reason (intent) from first words* with streaming transcript + intent classifier. Output: Top 3 intents with confidence.
- **Decision gate:** Recording consent given? ✓ Start live assist · ✗ No transcript, manual notes
- **Writes back:** CRM: contact opened with booking link.

### 2. Live conversation (During the contact)

- **Who and what:** Human agent: suggested answers and next steps shown.
- **Systems:** Knowledge base, PSS reservations.
- **Data in:** Live transcript so far; Booking and fare rules; Knowledge articles with revision.
- **Model:** predicts *Next answer with article citation* with retrieval + LLM suggestion. Output: Suggested reply and linked article.
- **Decision gate:** Agent accepts the suggestion? ✓ Agent uses it, logs acceptance · ✗ Agent answers own way
- **Writes back:** Contact log: suggestion shown and accepted.

### 3. Wrap-up (After the contact)

- **Who and what:** Human agent: after-call summary drafted.
- **Systems:** CRM, LLM gateway.
- **Data in:** Full transcript; Actions taken in the booking.
- **Model:** predicts *Case summary with reason, actions and promises* with LLM summarisation. Output: Summary fields filled, agent edits.
- **Decision gate:** Agent confirms the summary? ✓ Save summary to the case · ✗ Agent rewrites it
- **Writes back:** CRM: case with summary and contact reason.

### 4. Weekly review (Every week)

- **Who and what:** Knowledge owner: find gaps where no good article existed.
- **Systems:** Data lakehouse, Knowledge base.
- **Data in:** Suggestions ignored; Repeat contacts; Handle time by intent.
- **Model:** none at this step.
- **Decision gate:** Acceptance above target? ✓ Keep retrieval settings · ✗ Write or fix articles
- **Writes back:** Knowledge base: new or fixed article.

## Human in the loop and fallback

- **Human in the loop:** The human agent decides every answer and every change; suggestions and summaries are drafts the agent accepts, edits or ignores.
- **Fallback:** Agents use the knowledge base search and write their own notes; contacts route as before.

## KPIs that move

- **Average handle time:** -60 seconds per call (illustrative)
- **First-contact resolution:** +5 points (illustrative)
- **Suggestion acceptance:** 45% of suggestions (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Wrong suggestion accepted: the agent repeats an outdated policy and the customer acts on it.
- **False negative:** Good answer not suggested: the agent searches by hand and handle time stays long.
- **Threshold rule:** Show a suggestion only with a current article citation; hide it below the confidence floor rather than guess.

## Guard rails

- Call recording consent before transcription
- No emotion scoring of agents (EU AI Act ban at work since Feb 2025)
- No individual agent ranking from the model
- Transcript retention limits under PDPPL and GDPR

## Connected flows

- [Customer support UC1: Virtual agent for self-service (GenAI with tools)](08-uc1-virtual-agent-for-self-service-genai-with-tools.md)
- [Customer support UC4: Voice of customer analytics](08-uc4-voice-of-customer-analytics.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
