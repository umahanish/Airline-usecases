# 09 · UC5 Crew self-service assistant (GenAI)

[Flows index](../README.md) · [Crew page](../../docs/09-crew-management.md#uc5-crew-self-service-assistant-genai) · [Interactive explorer](../index.html#09-uc5)

> Answer crew questions on the agreement and manuals with citations, look up the crew member's own roster read-only, and pass swap requests to the rules engine and the crew desk.

![End-to-end swimlane for Crew self-service assistant (GenAI)](../svg/09-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A crew member asks a question in the crew app, at any time of day. |
| Who owns the decision | Crew services manager |
| Who else acts | Crew member: asks and submits swap requests<br>Crew desk: approves swaps the rules engine allows<br>Document owner: keeps the agreement and manuals current<br>Union representative: agrees the assistant stays informational |
| Systems touched | Crew app, LLM gateway, Crew management system, Document library |
| Technique | RAG over the crew agreement and operations manual with citations, read-only roster lookups, and a rules engine for swaps; the assistant never approves. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Question asked**<br>Any time | Intent and entities (rule, roster, swap) | Crew member's rank, base and fleet<br>Their own roster (read only)<br>Agreement and manual revision in force | Other crew members' rosters (no access)<br>Crew desk decision |
| 2 | **Rule answer**<br>Seconds | Grounded answer citing the agreement clause | Clauses retrieved for the question<br>Own duties that the question names<br>Revision date of each clause | Whether the crew desk reads it the same way |
| 3 | **Swap request**<br>Minutes to days | *No model: rule, review or person* | Duty and rest limits after the swap<br>Qualifications for the pairing<br>Agreement swap rules | Later roster changes |
| 4 | **Monthly review**<br>Every month | *No model: rule, review or person* | Handover reasons<br>Answers rated wrong<br>Questions with no clause found | · |

## Stage by stage

### 1. Question asked (Any time)

- **Who and what:** Crew member: crew member asks a rule or roster question.
- **Systems:** Crew app, LLM gateway.
- **Data in:** Question text; Crew member identity and role.
- **Model:** predicts *Intent and entities (rule, roster, swap)* with small-tier LLM classifier. Output: Intent with confidence.
- **Decision gate:** Informational question? ✓ Answer from documents · ✗ Route swap to the rules engine
- **Writes back:** Assistant log: intent, no raw text kept.

### 2. Rule answer (Seconds)

- **Who and what:** Crew self-service assistant: answer with the clause it used.
- **Systems:** Document library, LLM gateway.
- **Data in:** Retrieved clauses with revision; Own roster duties.
- **Model:** predicts *Grounded answer citing the agreement clause* with large-tier LLM over retrieved clauses. Output: Answer with clause id and grounding check.
- **Decision gate:** Cites a retrieved clause? ✓ Send answer with citation · ✗ Hand to the crew desk
- **Writes back:** Assistant log: sources cited.

### 3. Swap request (Minutes to days)

- **Who and what:** Crew desk: rules engine checks the swap, desk decides.
- **Systems:** Crew management system, Crew app.
- **Data in:** Swap request; Both crew rosters (system only).
- **Model:** none at this step.
- **Decision gate:** Rules engine says legal? ✓ Send to crew desk to approve · ✗ Explain the rule that blocks it
- **Writes back:** Crew management system: swap request pending.

### 4. Monthly review (Every month)

- **Who and what:** Crew services manager: find wrong or unanswered questions.
- **Systems:** Data lakehouse, Evaluation set.
- **Data in:** Handovers to the crew desk; Crew ratings of answers.
- **Model:** none at this step.
- **Decision gate:** Answer accuracy over target? ✓ Keep prompt and model · ✗ Fix documents, add to eval set
- **Writes back:** Evaluation set: failed questions added.

## Human in the loop and fallback

- **Human in the loop:** The assistant only informs; the rules engine checks legality and the crew desk approves every swap or roster change.
- **Fallback:** Crew call or message the crew desk and search the document library themselves.

## KPIs that move

- **Crew-desk contacts:** -30% (illustrative)
- **Answers with a correct citation:** 95% on eval set (illustrative)
- **Swap request turnaround:** 4 hours, was 2 days (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Confident wrong rule answer: crew plan rest or a swap on it, a grievance or a legality problem.
- **False negative:** Hands over a question it could answer: one more call to the crew desk.
- **Threshold rule:** Answer only with a retrieved clause; anything about legality of a specific duty goes to the rules engine.

## Guard rails

- Informational only: task allocation by AI is EU AI Act high-risk
- Crew see only their own roster
- No monitoring or scoring of crew from questions

## Connected flows

- [Crew UC1: Pairing and rostering optimisation](09-uc1-pairing-and-rostering-optimisation.md)
- [Corporate UC4: HR knowledge assistant and policy search](10-uc4-hr-knowledge-assistant-and-policy-search.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
