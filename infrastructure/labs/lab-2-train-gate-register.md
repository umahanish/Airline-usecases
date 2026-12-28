# Lab 2: Train, gate and register the models

[Labs](README.md) · previous: [Lab 1](lab-1-run-the-platform.md) · next: [Lab 3 Stream and score](lab-3-stream-and-score.md)

**Goal:** see how a model earns its place in production: its errors turned into money, compared with
today's rule, gated, registered with lineage, promoted, and rolled back. **Time:** 45 minutes.
**Cost:** free. **Needs:** lab 1 running.

## The idea

A model that scores 0.78 AUC means nothing to the operations centre. What they ask is: does it
cost less than what we do today? [`train.py`](../app/airline_ai/train.py) answers that with
**illustrative** costs: a delay nobody acted on early costs 3,000 USD, a false alert 400 USD. For
no-shows, an empty seat costs 250 USD and a denied boarding 900 USD.

| Model | Today's rule it must beat | Gate |
|---|---|---|
| Delay (gradient-boosted trees, calibrated) | Alert when the inbound aircraft is later than the turnaround buffer | AUC at least 0.70, calibration error at most 0.05, cheaper than the rule |
| No-show (the same technique, per booking) | One average no-show rate for every flight | AUC at least 0.65, calibration error at most 0.05, cheaper than the rule |

## Steps

Run from `infrastructure/app`.

**1. List what the registry holds:**

```bash
docker compose run --rm trainer python -m airline_ai.registry list
```

Expected:

```text
delay   v1   production tier 4  gate PASS  auc 0.7761  cost 252333  data 6898e12f0402  2026-12-28T10:05:40Z
noshow  v1   production tier 4  gate PASS  auc 0.7698  cost 291.0  data ce9e74f15d14  2026-12-28T10:05:41Z
```

`cost` is the model's cost per 1,000 flights (delay) or per flight (no-show), `data` the first
characters of the training file's checksum: the lineage that tells you exactly which data made it.

**2. Read the full record of one version.** The registry is a JSON file in the lake:

```bash
docker compose run --rm trainer python -c "import json; r=json.load(open('/data/models/registry.json')); v=r['models']['delay']['versions'][0]; print(json.dumps({k: v[k] for k in ('metrics','gate','feature_set','sha256','risk_tier')}, indent=2))"
```

Look for `cost_per_1000_flights_model_usd` against `cost_per_1000_flights_rule_usd`: the model is
about three times cheaper than today's rule on this data. Look at `alert_threshold`: the training run
picked the alert threshold that costs least, not 0.5.

**3. Train a new version on newer data** (the hub's new runway, which lab 6 explores):

```bash
docker compose run --rm trainer python -m airline_ai.train --model delay --scenario new-runway --promote
docker compose run --rm trainer python -m airline_ai.registry list
```

Expected: `delay v2 ... production`, and `delay v1 ... archived`. One production version at a time;
the old one stays for rollback.

**4. Make the delay service use it now** (it also checks every 60 seconds):

```bash
curl -s -X POST localhost:8081/reload
```

Windows (PowerShell): `Invoke-RestMethod -Method Post http://localhost:8081/reload`

Expected: `{"reloaded": true, "model_version": 2}`.

**5. Roll back:**

```bash
docker compose run --rm trainer python -m airline_ai.registry rollback delay
curl -s -X POST localhost:8081/reload
```

Expected: `delay rolled back: v1 is in production`, then `"model_version": 1`.

**6. Try to cheat the gate.** Tier 1 and Tier 2 models need a named approver before production
(the model risk review in section 14). The unit test `test_tier_2_needs_a_named_approver` shows it.
Run it:

```bash
python -m unittest tests.test_platform.TrainingAndRegistry -v
```

Expected: five tests `ok`, including `test_failed_gate_cannot_be_promoted` and `test_tampered_artefact_is_refused`.

## Check it worked

- [ ] You can say, in one sentence with a number, why the delay model is worth running.
- [ ] `registry list` showed v2 in production after step 3, and v1 again after step 5.
- [ ] You can name the three things the registry refuses: a failed gate, a changed feature set, a changed artefact.

## If it fails

| What you see | What to do |
|---|---|
| `no route for POST /reload` or connection refused | The delay service is not running: `docker compose up -d --wait` |
| `failed its evaluation gate` | That is the gate working. Read the reasons in the `train` output |
| `artefact checksum does not match the registry` | A model file was changed after registration. Train again; never edit artefacts |

## What you learned

- Evaluate a model in money against today's rule, and pick its threshold for cost, not for accuracy.
- A registry is lineage plus rules: which data, which features, which gate, which approver.
- Promotion and rollback are one command each, and the services follow without a redeploy.
