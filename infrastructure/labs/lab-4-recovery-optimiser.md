# Lab 4: Recover from a disruption

[Labs](README.md) · previous: [Lab 3](lab-3-stream-and-score.md) · next: [Lab 5 The GenAI agent](lab-5-genai-agent.md)

**Goal:** see machine learning and operations research work together: the delay model says which
flights are at risk, and a solver proposes which spare aircraft should take which flight. A person
approves. **Time:** 30 minutes. **Cost:** free. **Needs:** lab 3, step 1 (flights scored).

## The problem in one picture

Each late flight can keep its own aircraft (and its delay) or take one of the spare aircraft at the
hub, if the type fits and it has enough seats. Each spare can go to one flight only. That is an
**assignment problem**, and the Hungarian algorithm solves it exactly in milliseconds.

```text
                 SPARE-01 (narrow)   SPARE-02 (narrow)   SPARE-04 (wide)   keep own aircraft
 flight A (narrow)       9,800              16,300            impossible          63,200
 flight B (narrow)       9,500              15,800            impossible          41,700
 flight C (wide)       impossible          impossible           31,000            88,000
   cost in USD (ILLUSTRATIVE): passenger delay minutes x 1.5, plus 4,000 per swap; a sketch, not your run's numbers
```

## Steps

**1. Ask for a plan for the flights the delay service flags now:**

```bash
curl -s localhost:8082/plan/auto
```

Windows (PowerShell): `Invoke-RestMethod http://localhost:8082/plan/auto | ConvertTo-Json -Depth 5`

Expected: `flagged_flights`, a list of `swaps` with `spare_tail`, the expected delay now and with the
swap, `saving_usd`, a list of flights `kept` on their own aircraft, and `status` saying that an
operations controller approves each swap.

**2. Plan your own scenario.** Two late narrow-body flights, one late wide-body, two spare narrow-bodies:

Mac/Linux:

```bash
curl -s localhost:8082/plan -d '{
 "flights": [
  {"flight_id": "XX1", "inbound_delay_min": 120, "turnaround_buffer_min": 30, "p_delay_15": 0.9, "distance_km": 900,  "load_factor": 0.9},
  {"flight_id": "XX2", "inbound_delay_min": 60,  "turnaround_buffer_min": 45, "p_delay_15": 0.6, "distance_km": 1400, "load_factor": 0.7},
  {"flight_id": "XX3", "inbound_delay_min": 100, "turnaround_buffer_min": 30, "p_delay_15": 0.8, "distance_km": 7000, "load_factor": 0.9}],
 "tails": [
  {"tail": "T1", "aircraft_type": "narrow", "ready_in_min": 10, "seats": 180},
  {"tail": "T2", "aircraft_type": "narrow", "ready_in_min": 50, "seats": 180}]}'
```

Windows: put the same JSON in `plan.json`, then
`Invoke-RestMethod -Method Post http://localhost:8082/plan -Body (Get-Content plan.json -Raw) -ContentType application/json`.

Expected: XX1 takes T1; XX3 keeps its own aircraft because no wide-body is spare; XX2 keeps its own
or takes T2, depending on whether 50 minutes is better than its own delay once the 4,000 USD swap
cost is counted.

**3. Change one thing at a time** and predict the answer before you run it: make T2 ready in 5
minutes; make XX2 full (`load_factor` 1.0); add a spare wide-body.

## Discuss (the architect's part)

- **Why does the optimiser not execute the swap?** The plan changes crew, catering and gates. The
  controller owns the decision, and the crew system checks crew legality first.
- **Which risk tier is this?** Tier 4 here. If the optimiser also assigned crew, it would be worker task
  allocation, a high-risk area under the EU AI Act Annex III: Tier 2, with bias tests, human review,
  logging and a named approver in the registry.
- **Where do the costs come from?** They are illustrative. In a real project, finance and operations
  agree them, and they go in the ADR, because they decide every answer the solver gives.

## Check it worked

- [ ] You predicted at least one of the step 3 answers before running it.
- [ ] You can say why this is an optimisation problem, not a prediction problem.

## If it fails

| What you see | What to do |
|---|---|
| `"flagged_flights": 0` | No flights are scored yet: run lab 3, step 1 |
| `cannot reach http://delay-service:8081` | `docker compose ps`: the delay service must be healthy |

## What you learned

- ML predicts, optimisation decides among options under hard rules, and a person approves.
- Solvers run as services next to ML on the same platform (layer 5), fed by the same predictions.
- Whether a use case is Tier 2 or Tier 4 can depend on one feature, such as assigning crew.
