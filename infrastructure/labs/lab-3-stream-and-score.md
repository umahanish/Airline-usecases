# Lab 3: Stream flight events, score them live

[Labs](README.md) · previous: [Lab 2](lab-2-train-gate-register.md) · next: [Lab 4 Recovery optimiser](lab-4-recovery-optimiser.md)

**Goal:** events in, predictions out, in seconds: a consumer group, online features, a dead-letter
stream, and a "what if" query for the operations centre. **Time:** 30 minutes. **Cost:** free.

## Steps

Run from `infrastructure/app`.

**1. Send the next 40 flights as events, with six disrupted** (a late inbound aircraft, a flow
restriction and bad weather):

```bash
docker compose run --rm replay
```

Expected: `sent 40 flight events (6 disrupted) to flight-events`.

**2. See the flights most likely to run late:**

```bash
curl -s localhost:8081/flights
```

Windows (PowerShell): `(Invoke-RestMethod http://localhost:8081/flights).flights | Format-Table`

Expected: up to 20 flights, highest `p_delay_15` first, each with `band` (`likely delayed`,
`possible delay` or `on time expected`) and the `model_version` that scored it.

**3. Look inside Redis:** the stream, the consumer group and one flight's online features.

```bash
docker compose exec redis redis-cli XINFO GROUPS flight-events
docker compose exec redis redis-cli --scan --pattern 'features:flight:*' | head -3
```

Then read one of the keys it printed, for example:

```bash
docker compose exec redis redis-cli GET features:flight:XX6092
```

`lag 0` in the group means every event was read. The features are what the model saw: the same
names, in the same order, that training used ([`features.py`](../app/airline_ai/features.py)).

**4. Send a broken event** and find it in the dead-letter stream:

```bash
docker compose run --rm replay python -m airline_ai.replay --bad
docker compose exec redis redis-cli XREVRANGE dead-letter + - COUNT 1
```

Expected: a `reason` field such as `feature inbound_delay_min=-40.0 is outside 0..1440`. A bad event
never stops the stream, and nothing is lost: someone can fix and replay it.

**5. Ask "what if":** what if the inbound aircraft for an evening flight were 90 minutes late?

Mac/Linux:

```bash
curl -s localhost:8081/predict -d '{"inbound_delay_min": 90, "turnaround_buffer_min": 40, "departure_hour": 19, "day_of_week": 4, "weather_score": 0.2, "atc_restriction": 0, "load_factor": 0.9, "taxi_out_min": 18, "distance_km": 2200}'
```

Windows (PowerShell):

```powershell
$f = @{inbound_delay_min=90; turnaround_buffer_min=40; departure_hour=19; day_of_week=4; weather_score=0.2; atc_restriction=0; load_factor=0.9; taxi_out_min=18; distance_km=2200}
Invoke-RestMethod -Method Post http://localhost:8081/predict -Body ($f | ConvertTo-Json) -ContentType application/json
```

Now change `inbound_delay_min` to 0 and ask again. The difference is the model's view of the knock-on delay.

## Check it worked

- [ ] `XINFO GROUPS` shows the group `delay-scorer` with `lag` 0.
- [ ] The dead-letter stream holds your broken event with its reason.
- [ ] You can explain why training and live scoring must read features from one definition.

## If it fails

| What you see | What to do |
|---|---|
| `/flights` returns `"total": 0` | Step 1 did not run, or the delay service has no model: `curl localhost:8081/health` |
| `"stream_lag"` keeps growing | `docker compose logs delay-service`: look for `consumer_error` |
| `/predict` answers `missing feature ...` | Send all nine features; the error names the missing one |

## What you learned

- A consumer group shares a stream between pods, so the scorer scales by adding pods (lab 7).
- Validate events before scoring them; send the bad ones to a dead-letter stream with the reason.
- Online features are the feature store's other half: the same definitions as training, served fast.
