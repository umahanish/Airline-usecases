# 01 · UC5 OCC copilot (GenAI)

[Flows index](../README.md) · [Operations page](../../docs/01-airline-operations.md#uc5-occ-copilot-genai) · [Interactive explorer](../index.html#01-uc5)

> A read-only assistant that answers controller questions from manuals, NOTAMs and past events, with a citation on every answer and no write actions.

![End-to-end swimlane for OCC copilot (GenAI)](../svg/01-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Shift start briefing, a controller question during the shift, and the shift handover. |
| Who owns the decision | Duty operations controller |
| Who else acts | Operations controller: asks, checks the source, decides<br>Ops manual owner: publishes the current revision<br>LLM platform team: owns gateway, retrieval and evaluation<br>Safety office: reviews answers in safety topics |
| Systems touched | LLM gateway, Document store (ops manual, NOTAMs), AODB (read only), OCC event log |
| Technique | Retrieval-augmented generation over manuals, NOTAMs and past disruption logs, with read-only tool calls for live flight status. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 1: flight safety, human always decides |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Content refresh**<br>Every hour | *No model: rule, review or person* | Revision number and effective date<br>NOTAM validity window | Which questions controllers will ask |
| 2 | **Shift briefing**<br>Shift start | Briefing points relevant to this shift | NOTAMs valid in the shift<br>Open events and owners<br>Flights flagged by the delay model | Events that start in the shift |
| 3 | **Live question**<br>During the shift | Answer grounded in the retrieved passages | Question and flight in context<br>Retrieved passages and scores<br>Live flight status | Whether the answer was correct |
| 4 | **Shift handover**<br>Shift end | Handover summary of open events and actions | Events opened and closed<br>Actions still open | How the next shift resolves them |
| 5 | **Weekly evaluation**<br>Every week | *No model: rule, review or person* | Groundedness and citation accuracy<br>Answers on outdated revisions | · |

## Stage by stage

### 1. Content refresh (Every hour)

- **Who and what:** LLM platform team: index new NOTAMs and manual revisions.
- **Systems:** Document store (ops manual, NOTAMs), Vector index.
- **Data in:** NOTAM feed; Ops manual revisions; Closed event logs.
- **Model:** none at this step.
- **Decision gate:** Revision current and approved? ✓ Index, retire old revision · ✗ Quarantine, alert owner
- **Writes back:** Vector index: current revision chunks.

### 2. Shift briefing (Shift start)

- **Who and what:** Operations controller: draft briefing of NOTAMs and open events.
- **Systems:** LLM gateway, AODB (read only), OCC event log.
- **Data in:** Active NOTAMs for the network; Open events from last shift; Today's flights at risk.
- **Model:** predicts *Briefing points relevant to this shift* with RAG summary with citations. Output: Points each with source and revision.
- **Decision gate:** Every point cited to a source? ✓ Show briefing · ✗ Drop the uncited point
- **Writes back:** Copilot log: briefing and sources.

### 3. Live question (During the shift)

- **Who and what:** Operations controller: answer a question with live status.
- **Systems:** LLM gateway, AODB (read only), Document store (ops manual, NOTAMs).
- **Data in:** Controller question; Retrieved manual and NOTAM passages; Live flight status (read tool).
- **Model:** predicts *Answer grounded in the retrieved passages* with RAG with read-only tool calls. Output: Answer, citations and groundedness score.
- **Decision gate:** Answer grounded and cited? ✓ Show answer with sources · ✗ Say not found, show passages
- **Writes back:** Copilot log: question, answer, sources.

### 4. Shift handover (Shift end)

- **Who and what:** Operations controller: draft handover of open events.
- **Systems:** LLM gateway, OCC event log.
- **Data in:** Event log entries this shift; Decisions taken and open actions.
- **Model:** predicts *Handover summary of open events and actions* with LLM summary of the event log. Output: Draft note with links to each event.
- **Decision gate:** Controller signs off the note? ✓ Controller saves to event log · ✗ Controller edits the draft
- **Writes back:** OCC event log: handover note (saved by controller).

### 5. Weekly evaluation (Every week)

- **Who and what:** LLM platform team: score answers against a test set.
- **Systems:** LLM gateway, Evaluation store.
- **Data in:** Logged answers and thumbs down; Golden question set.
- **Model:** none at this step.
- **Decision gate:** Groundedness inside band? ✓ Keep prompt and model · ✗ Fix retrieval, block release
- **Writes back:** LLM gateway: approved prompt and model version.

## Human in the loop and fallback

- **Human in the loop:** The controller reads every source and decides. The copilot has no write tools; only the controller saves a note to the event log.
- **Fallback:** Controllers search the document store and NOTAM system by hand, as today.

## KPIs that move

- **Time to find the right procedure:** From 6 to 1 minute (illustrative)
- **Answers with a valid citation:** 99% (illustrative)
- **Answers on an outdated revision:** 0 per week (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Confident wrong answer: a controller acts on a made-up or outdated rule in a safety setting.
- **False negative:** Refuses a question it could answer: the controller searches by hand, time lost.
- **Threshold rule:** Answer only above the groundedness bar and always cite; the copilot never replaces the manual or a required check.

## Guard rails

- Read-only, no write actions
- Cite every answer to source and revision
- Current approved revision only
- Prompts and answers logged

## Connected flows

- [Operations UC1: Delay and disruption prediction](01-uc1-delay-and-disruption-prediction.md)
- [Operations UC2: Disruption recovery optimisation](01-uc2-disruption-recovery-optimisation.md)
- [Corporate UC1: Safety report analytics](10-uc1-safety-report-analytics.md)
- [Engineering UC4: Engineer troubleshooting assistant (GenAI)](03-uc4-engineer-troubleshooting-assistant-genai.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
