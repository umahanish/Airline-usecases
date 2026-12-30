# 10 · UC4 HR knowledge assistant and policy search

[Flows index](../README.md) · [Corporate page](../../docs/10-corporate.md#uc4-hr-knowledge-assistant-and-policy-search) · [Interactive explorer](../index.html#10-uc4)

> Answer staff policy questions with citations, show an employee their own records through read tools, and turn requests into HR or manager tasks instead of approving them.

![End-to-end swimlane for HR knowledge assistant and policy search](../svg/10-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | An employee asks a question in the staff portal or chat. |
| Who owns the decision | HR operations manager |
| Who else acts | Employee: asks and confirms requests<br>HR advisor: takes handovers and sensitive cases<br>Line manager: approves leave and other requests<br>Policy owner: keeps policies current |
| Systems touched | Staff portal, LLM gateway, HR system, Policy library |
| Technique | RAG over HR policies with role-based access, read tools for the employee's own records, and write tools that only create requests. |
| Maturity, wave, risk | Proven, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Question asked**<br>Any time | Intent and topic, plus access scope | Employee role, grade and location<br>Contract type<br>Policy revision in force | Other employees' records (no access)<br>HR decision |
| 2 | **Policy answer**<br>Seconds | Grounded answer with policy citation | Sections allowed for this role<br>Local variant of the policy<br>Section revision date | Whether the case has exceptions |
| 3 | **Own record or request**<br>Minutes | Right tool and arguments (read or request) | Own balances and records<br>Approval chain for the request | Manager's decision |
| 4 | **Monthly review**<br>Every month | *No model: rule, review or person* | Questions with no section found<br>Answers rated wrong<br>Tickets by topic | · |

## Stage by stage

### 1. Question asked (Any time)

- **Who and what:** Employee: classify the question and set access scope.
- **Systems:** Staff portal, LLM gateway.
- **Data in:** Question text; Signed-in employee identity.
- **Model:** predicts *Intent and topic, plus access scope* with small-tier LLM classifier. Output: Intent with confidence.
- **Decision gate:** Own data or policy only? ✓ Retrieve allowed sections · ✗ Refuse, route to HR
- **Writes back:** Assistant log: intent, no raw text kept.

### 2. Policy answer (Seconds)

- **Who and what:** HR knowledge assistant: answer with the policy section it used.
- **Systems:** Policy library, LLM gateway.
- **Data in:** Retrieved policy sections; Employee's location and contract.
- **Model:** predicts *Grounded answer with policy citation* with large-tier LLM over allowed sections. Output: Answer with section id and grounding check.
- **Decision gate:** Cites a retrieved section? ✓ Send answer with citation · ✗ Open HR ticket with context
- **Writes back:** HR ticketing: case only on handover.

### 3. Own record or request (Minutes)

- **Who and what:** Line manager: read own record or create a request.
- **Systems:** HR system, Staff portal.
- **Data in:** Own leave balance and payslip; Request details.
- **Model:** predicts *Right tool and arguments (read or request)* with LLM tool selection. Output: Tool call checked against allowed list.
- **Decision gate:** Read only? ✓ Answer from own record · ✗ Create request, manager approves
- **Writes back:** HR system: request pending approval.

### 4. Monthly review (Every month)

- **Who and what:** HR operations manager: find policy gaps and wrong answers.
- **Systems:** Data lakehouse, Evaluation set.
- **Data in:** Handovers and ratings; HR ticket volume.
- **Model:** none at this step.
- **Decision gate:** Accuracy over target? ✓ Keep prompt and model · ✗ Fix policy text, add evals
- **Writes back:** Evaluation set: failed questions added.

## Human in the loop and fallback

- **Human in the loop:** The assistant never approves anything; managers approve requests and HR advisors take sensitive cases such as grievances or health.
- **Fallback:** Staff portal search and HR tickets answered by advisors.

## KPIs that move

- **HR ticket volume:** -40% on policy questions (illustrative)
- **Answers with a correct citation:** 95% on eval set (illustrative)
- **Access-control breaches:** Zero in red-team tests (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Shows data the employee may not see, or a confident wrong policy: a privacy breach or a grievance.
- **False negative:** Refuses a question it could answer: one more HR ticket.
- **Threshold rule:** Access control runs before retrieval, never in the prompt; answer only with a retrieved, allowed section.

## Guard rails

- Role-based access to personal data
- PDPPL and GDPR for employee data
- Write tools create requests, never approve

## Connected flows

- [Crew UC5: Crew self-service assistant (GenAI)](09-uc5-crew-self-service-assistant-genai.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
