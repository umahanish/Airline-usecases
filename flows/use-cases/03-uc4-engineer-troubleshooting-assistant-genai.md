# 03 · UC4 Engineer troubleshooting assistant (GenAI)

[Flows index](../README.md) · [Engineering page](../../docs/03-engineering-mro.md#uc4-engineer-troubleshooting-assistant-genai) · [Interactive explorer](../index.html#03-uc4)

> Answer a line engineer's fault question during a short ground time with the exact manual task and revision, plus past fixes on the fleet.

![End-to-end swimlane for Engineer troubleshooting assistant (GenAI)](../svg/03-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A fault is reported in flight or on arrival, and the engineer asks the assistant on a tablet. Window is relative to the next departure. |
| Who owns the decision | Certifying line engineer |
| Who else acts | Line engineer: asks, follows the approved task<br>Maintenance control: decides delay, swap or deferral<br>Technical publications: loads current manual revisions<br>LLM platform team: owns retrieval and evaluation |
| Systems touched | LLM gateway, Maintenance manual library, MIS (maintenance information system), ACARS |
| Technique | Retrieval-augmented generation over maintenance and fault isolation manuals and past work orders, with a citation to the exact task. |
| Maturity, wave, risk | Emerging, Wave 2, Tier 1: flight safety, human always decides |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Fault reported**<br>T-120m to T-75m | Fault isolation tasks most likely to apply | Fault code and system<br>Past fixes for this code on the fleet<br>Ground time before next departure | Engineer's findings on the aircraft<br>Whether the fault resets |
| 2 | **Fault isolation**<br>T-75m to T-30m | Answer citing the exact task and revision | Findings so far<br>Tasks already done<br>Current manual revision | Final fix<br>Parts needed |
| 3 | **Fix or defer**<br>T-30m to T-15m | *No model: rule, review or person* | Fault cleared or not<br>MEL relief available | Fault recurs on next flights |
| 4 | **Fix review**<br>T+24h to T+30d | *No model: rule, review or person* | Citation accuracy<br>Fixes that held<br>Answers on an old revision | · |

## Stage by stage

### 1. Fault reported (T-120m to T-75m)

- **Who and what:** Maintenance control: pre-load likely tasks before arrival.
- **Systems:** ACARS, MIS (maintenance information system), LLM gateway.
- **Data in:** Fault message from the aircraft; Tail defect history.
- **Model:** predicts *Fault isolation tasks most likely to apply* with retrieval ranking over manuals and work orders. Output: Top 3 tasks with revision and past fix rate.
- **Decision gate:** Fix likely within ground time? ✓ Send engineer with the task · ✗ Warn ops, plan swap or defer
- **Writes back:** MIS: pre-arrival work order with tasks; AODB: technical delay risk.

### 2. Fault isolation (T-75m to T-30m)

- **Who and what:** Line engineer: ask questions, get cited manual steps.
- **Systems:** LLM gateway, Maintenance manual library.
- **Data in:** Engineer question and findings; Retrieved manual passages.
- **Model:** predicts *Answer citing the exact task and revision* with RAG with citations, revision filter. Output: Answer, task reference and groundedness.
- **Decision gate:** Cited task in current revision? ✓ Show answer and task link · ✗ Refuse, open the manual search
- **Writes back:** Assistant log: question, answer, sources.

### 3. Fix or defer (T-30m to T-15m)

- **Who and what:** Line engineer: do the approved task, or defer under MEL.
- **Systems:** MIS (maintenance information system).
- **Data in:** Task result; MEL item and conditions.
- **Model:** none at this step.
- **Decision gate:** Fixed and signed off in time? ✓ Release aircraft to service · ✗ Defer under MEL or delay
- **Writes back:** MIS: signed task or deferred defect; AODB: aircraft released or delay estimate.

### 4. Fix review (T+24h to T+30d)

- **Who and what:** LLM platform team: check answers, fix outcomes and revisions.
- **Systems:** Evaluation store, Maintenance manual library, Model registry.
- **Data in:** Engineer ratings; Repeat of the same fault; Manual revision changes.
- **Model:** none at this step.
- **Decision gate:** Groundedness inside band? ✓ Keep prompt and model · ✗ Fix retrieval, block release
- **Writes back:** LLM gateway: approved prompt and model version.

## Human in the loop and fallback

- **Human in the loop:** The engineer follows the approved manual task, not the assistant's words, and certifying staff sign off; maintenance control decides any delay or deferral.
- **Fallback:** Manual search in the maintenance manual library and calls to technical services.

## KPIs that move

- **Fault isolation time:** -30% on night shifts (illustrative)
- **Answers with a valid task citation:** 99% (illustrative)
- **Technical delays over 15 minutes:** -10% (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Confident wrong or outdated task: wasted time on the ramp and a risk of doing the wrong procedure.
- **False negative:** Assistant refuses a question it could answer: the engineer searches by hand, ground time lost.
- **Threshold rule:** Answer only with a citation to the current revision; the assistant never replaces the manual task or sign-off.

## Guard rails

- Engineer follows the approved task only
- Current revision only, revision shown
- Manual licence terms respected
- No write actions

## Connected flows

- [Engineering UC3: Technical log and defect text mining](03-uc3-technical-log-and-defect-text-mining.md)
- [Engineering UC1: Predictive maintenance on aircraft systems](03-uc1-predictive-maintenance-on-aircraft-systems.md)
- [Operations UC5: OCC copilot (GenAI)](01-uc5-occ-copilot-genai.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
