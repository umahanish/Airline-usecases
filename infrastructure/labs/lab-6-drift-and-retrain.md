# Lab 6: Drift and retraining

[Labs](README.md) · previous: [Lab 5](lab-5-genai-agent.md) · next: [Lab 7 Kubernetes](lab-7-kubernetes-kind.md)

**Goal:** two things change in the world, and you find out which monitor notices each one. This is
the drill question from section 14: "explain drift with an airline example, say which monitor fires
first and what you do next". **Time:** 45 minutes. **Cost:** free.

## The two changes (both synthetic)

| Scenario | What changed | What kind of drift |
|---|---|---|
| `new-runway` | A new runway at the hub: taxi-out times fall by about 8 minutes, fewer flights run late | **Data drift:** a feature's distribution moved |
| `new-competitor` | A low-cost rival on leisure routes: more saver fares and more no-shows there | **Concept drift:** the features look almost the same, but what they mean changed |

## Steps

Run from `infrastructure/app`.

**1. The baseline is stable:**

```bash
docker compose run --rm drift python -m airline_ai.drift --model delay --scenario baseline
```

Expected: every PSI below 0.1, and `status: STABLE`.

**2. The new runway:**

```bash
docker compose run --rm drift
```

Expected: `PSI 2.2 taxi_out_min ACT`, and `status: ACT`. The command exits with code 2, which a
pipeline or a Kubernetes CronJob turns into a failed job and an alert. Data drift fires first,
before anyone has the labels to know whether the model got worse.

**3. The new competitor:**

```bash
docker compose run --rm drift python -m airline_ai.drift --model noshow --scenario new-competitor --last 20000
```

Expected: all PSI values low, so data drift says "stable", but:

```text
  KPI leisure_route=1    predicted 0.041  actual 0.111  gap +173% on 7060 rows ACT
status: ACT
```

The model predicts *fewer* no-shows on leisure routes (it learned that saver fares rarely no-show),
while reality brought almost three times more. Only the KPI monitor, which compares predictions with
what happened, sees it, and only for the segment: across all routes the gap is smaller.

**4. Retrain on the new runway data and promote** (the gate still applies):

```bash
docker compose run --rm trainer python -m airline_ai.train --model delay --scenario new-runway --promote
curl -s -X POST localhost:8081/reload
docker compose run --rm drift
```

Expected: the new version passes its gate and goes to production, and the drift check against the
new-runway data is now stable: the new model's training profile already includes the new runway.

**5. Think before you retrain the no-show model.** Retraining on the competitor data works here only
because the synthetic data already has the new labels. In real life the no-show labels arrive after
the flights depart. Write down, in three sentences, what you would do in the weeks between the KPI
alert and enough new labels (hint: a temporary correction factor for the affected segment, a smaller
overbooking cap, and a person in revenue management watching it).

## Check it worked

- [ ] Step 2 showed data drift on `taxi_out_min`; step 3 showed concept drift only in the KPI.
- [ ] After step 4 the delay drift check is stable again.
- [ ] You can answer the section 14 interview question in under a minute.

## If it fails

| What you see | What to do |
|---|---|
| `no delay model in production` | Run lab 2, or `docker compose run --rm trainer` |
| Step 4's new version `FAIL`s its gate | Read the reasons; the old version stays in production, which is the point of a gate |

## What you learned

- Data drift (PSI on features) is early and cheap; concept drift needs predictions compared with outcomes.
- Monitor segments, not only the average: a change on one kind of route hides in the total.
- Retraining is a pipeline step with a gate, not a reflex: sometimes the right first move is a
  business rule while the labels arrive.
