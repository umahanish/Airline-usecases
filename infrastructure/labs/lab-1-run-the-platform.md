# Lab 1: Run the platform locally

[Labs](README.md) · previous: [Lab 0 Setup](00-setup.md) · next: [Lab 2 Train, gate and register](lab-2-train-gate-register.md)

**Goal:** the whole platform on your laptop, and a smoke test that proves every part can reach the
parts it needs. **Time:** 30 minutes. **Cost:** free.

## What starts

```text
                     ┌──────────── backend network (internal: no internet) ─────────────┐
 your laptop ──► virtual-agent :8080 ──► llm-gateway :8083 ──► offline model (or Ollama, lab 5)
             ──► delay-service :8081 ──► redis (stream, online features, budgets, cache)
             ──► recovery-optimiser :8082 ──► delay-service
                 virtual-agent ──► postgres (claims, forecasts, audit)
                 init (once): synthetic lake + first models ──► platform-data volume
```

Only the four APIs are published, and only on `127.0.0.1`. Redis and PostgreSQL are only on the
internal network: nothing outside Docker can reach them, and they cannot reach the internet. The four
API containers also join a second network, `edge`, because Docker can publish ports only from a
network with a way out. In Kubernetes (lab 7) the NetworkPolicies close that way out.

## Steps

Run everything from `infrastructure/app`.

**1. Create `.env` with a database password.** Compose reads it; Git ignores it.

Windows (PowerShell):

```powershell
Copy-Item .env.example .env
$pw = -join ((48..57) + (97..102) | Get-Random -Count 32 | ForEach-Object {[char]$_})
(Get-Content .env) -replace '^POSTGRES_PASSWORD=.*', "POSTGRES_PASSWORD=$pw" | Set-Content .env
```

Mac/Linux:

```bash
cp .env.example .env
sed -i.bak "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 16)/" .env && rm .env.bak
```

**2. Start everything:**

```bash
docker compose up --build -d --wait
```

Expected, after two to four minutes the first time: each container `Healthy`, and `init` `Exited`.
`init` made the synthetic lake and trained the first two models. Read what it did:

```bash
docker compose logs init
```

Expected: `delay v1: {'auc': 0.77, ...}`, `gate: PASS`, `promoted to production`, and the same for `noshow v1`.

**3. See what runs:**

```bash
docker compose ps
```

Expected: `delay-service`, `llm-gateway`, `postgres`, `recovery-optimiser`, `redis` and `virtual-agent`, each `(healthy)`.

**4. Run the smoke test** inside the platform network:

```bash
docker compose run --rm smoke
```

Expected, ending with:

```text
PASS  2. stream -> delay-service scored 40 events: scored 40, lag 0
PASS  3. optimiser -> delay-service: recovery plan: 20 flagged, 3 swaps, saving 51442 USD (illustrative)
PASS  4. gateway redacts personal data: model llama3.2:3b, answer 'Passenger mail [EMAIL] asks about bag delays.'
PASS  5. agent -> retrieval -> gateway: answer with a source: ... ['baggage#checked-baggage-allowance (revision 2026-10-01)']
PASS  6. no-show batch -> database: forecasts per flight: 40 rows, ...

16 of 16 checks passed. Every part can reach the parts it needs.
```

Your numbers can differ a little. The model name says `llama3.2:3b` although no model runs yet:
it is the name the offline provider reports, so the logs look the same with and without Ollama.

**5. Prove the backend network is closed.** Redis is only on it:

```bash
docker compose exec redis wget -q -T 5 -O /dev/null https://pypi.org
```

Expected: `wget: bad address 'pypi.org'`. That error is the success: the container has no way out.

**6. Stop it when you are done:**

```bash
docker compose down          # keeps the data volumes (the lake, the models, the database)
docker compose down -v       # also deletes them: a clean start next time
```

## Read the logs

Every service writes one JSON line per event and never logs raw prompts or personal data:

```bash
docker compose logs llm-gateway --tail 5
```

Expected lines like `{"event": "llm_call", "team": "customer-support", "tier": "small", "cached": false, "tokens_in": 121, "redactions": 0, "prompt_sha": "199a165d9f5d"}`.

## Check it worked

- [ ] The smoke test ends with `16 of 16 checks passed`.
- [ ] Step 5 printed `bad address`.
- [ ] You can name which network each container is on, and why Redis has no published port.

## If it fails

The smoke test prints a **Fix:** line under each failed check. The common ones:

| What you see | What to do |
|---|---|
| `required variable POSTGRES_PASSWORD is missing a value` | Step 1 was skipped, or `.env` is not in `infrastructure/app` |
| `service "init" didn't complete successfully` | `docker compose logs init`. A gate failure on first training stops the platform on purpose |
| `password authentication failed for user "airline"` | The password changed after the database was created. `docker compose down -v`, then step 2 |
| `Bind for 127.0.0.1:8080 failed: port is already allocated` | Something else uses the port. Stop it, or change the left side of `ports` in `compose.yaml` |
| `FAIL 2. stream -> delay-service scored 40 events` | `docker compose logs delay-service`. A `consumer_error` line names the Redis problem |

## What you learned

- One shared platform runs four kinds of workload, each a few hundred lines of code.
- A smoke test that checks each connection tells you exactly which link is broken.
- Internal networks, published ports on `127.0.0.1` only, and no raw text in logs are the first
  zero-trust habits, and they cost nothing on a laptop.
