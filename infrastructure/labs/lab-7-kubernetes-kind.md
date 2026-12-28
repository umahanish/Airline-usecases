# Lab 7: The same platform on Kubernetes (kind)

[Labs](README.md) · previous: [Lab 6](lab-6-drift-and-retrain.md) · next: [Lab 8 Deploy to the cloud](lab-8-deploy-to-cloud.md)

**Goal:** the platform on a free local Kubernetes cluster, with the same files the cloud uses:
Deployments, a Job, CronJobs, autoscalers, disruption budgets and default-deny NetworkPolicies.
This is the rehearsal for lab 8. **Time:** 60 minutes. **Cost:** free. **Needs:** kind and kubectl
(lab 0), about 6 GB of memory for Docker.

## What changes from Compose

| Compose (labs 1 to 6) | Kubernetes (this lab) |
|---|---|
| `init` service | `Job/platform-init` |
| `docker compose run --rm noshow-batch` | `CronJob/noshow-forecast`, every hour at 5 past |
| `docker compose run --rm drift` | `CronJob/drift-check`, daily; a failed job is the alert |
| `docker compose run --rm smoke` | `CronJob/smoke-test`, suspended; you start it on demand |
| `.env` | `Secret/platform-secrets` (from your terminal here, from the cloud vault in lab 8) |
| Internal network | NetworkPolicies: deny everything, then allow each path by name |

## Steps

Run from `infrastructure`.

**1. Create the cluster:**

```bash
kind create cluster --name airline-ai --config k8s/overlays/kind/kind-cluster.yaml
kubectl get nodes
```

Expected: one node `Ready` after a minute or two.

**2. Build the image and load it into the cluster:**

```bash
docker build -t airline-ai:local app
kind load docker-image airline-ai:local --name airline-ai
```

**3. Check the manifests against the platform rules, then apply them:**

```bash
kubectl kustomize k8s/overlays/kind | python tools/check_manifests.py -
kubectl apply -k k8s/overlays/kind
```

Expected: `43 objects checked, 0 problems`, then a list of created objects. The pods wait for the
secret in the next step (`CreateContainerConfigError` for a minute is normal).

**4. Create the secret** with a new database password.

Mac/Linux:

```bash
PW=$(openssl rand -hex 16)
kubectl -n airline-ai create secret generic platform-secrets \
  --from-literal=POSTGRES_PASSWORD="$PW" \
  --from-literal=DATABASE_URL="postgresql://airline:$PW@postgres:5432/airline" \
  --from-literal=REDIS_URL="redis://redis:6379/0"
```

Windows (PowerShell):

```powershell
$pw = -join ((48..57) + (97..102) | Get-Random -Count 32 | ForEach-Object {[char]$_})
kubectl -n airline-ai create secret generic platform-secrets `
  --from-literal=POSTGRES_PASSWORD=$pw `
  --from-literal=DATABASE_URL="postgresql://airline:$pw@postgres:5432/airline" `
  --from-literal=REDIS_URL="redis://redis:6379/0"
```

**5. Wait for the first models and the services:**

```bash
kubectl -n airline-ai wait --for=condition=complete job/platform-init --timeout=10m
kubectl -n airline-ai rollout status deploy --timeout=5m
kubectl -n airline-ai get pods
```

Expected: `platform-init` `Completed`; `delay-service`, `llm-gateway`, `recovery-optimiser`,
`virtual-agent`, `redis-0` and `postgres-0` `Running` and `1/1` ready.

**6. Run the smoke test in the cluster:**

```bash
kubectl -n airline-ai create job smoke --from=cronjob/smoke-test
kubectl -n airline-ai wait --for=condition=complete job/smoke --timeout=5m
kubectl -n airline-ai logs job/smoke
```

Expected: `16 of 16 checks passed`, the same as lab 1.

**7. Prove a NetworkPolicy blocks what is not allowed.** The optimiser has no reason to talk to Redis:

```bash
kubectl -n airline-ai exec deploy/recovery-optimiser -- python -c "import socket; socket.create_connection(('redis', 6379), timeout=3); print('connected')"
```

Expected: `TimeoutError: timed out`. Now the same from the delay service, which is allowed:

```bash
kubectl -n airline-ai exec deploy/delay-service -- python -c "import socket; socket.create_connection(('redis', 6379), timeout=3); print('connected')"
```

Expected: `connected`. If the first command also connects, your kind does not enforce
NetworkPolicy: upgrade kind (these labs were written with v0.31.0) and recreate the cluster.

**8. Talk to the agent from your laptop:**

```bash
kubectl -n airline-ai port-forward svc/virtual-agent 8080:8080
```

In a second terminal, repeat lab 5, step 1. (`port-forward` reaches the pod through the kubelet, so
the agent's ingress policy does not apply to it; another pod in the namespace would be blocked.)

**9. Optional: Ollama in the cluster.** `kubectl apply -k k8s/overlays/kind-with-model`, then
`kubectl -n airline-ai exec deploy/ollama -- ollama pull llama3.2:3b`, then restart the gateway with
`kubectl -n airline-ai rollout restart deploy/llm-gateway`.

**10. Delete the cluster** when you are done: `kind delete cluster --name airline-ai`.

## Check it worked

- [ ] The smoke test passed 16 of 16 in the cluster.
- [ ] Step 7: the optimiser timed out, the delay service connected.
- [ ] You can name the objects that replaced each Compose service.

## If it fails

| What you see | What to do |
|---|---|
| `ErrImageNeverPull` or `ImagePullBackOff` for `airline-ai:local` | Step 2 was skipped, or you rebuilt the image: `kind load docker-image airline-ai:local --name airline-ai` again |
| Pods stay `CreateContainerConfigError` | The secret is missing or misnamed: `kubectl -n airline-ai get secret platform-secrets` |
| `platform-init` fails | `kubectl -n airline-ai logs job/platform-init` |
| `postgres-0` crash-loops after you changed the password | The old database keeps the old password: `kubectl -n airline-ai delete pvc data-postgres-0` and the pod, then step 4 again |
| Pods `Pending` | Docker has too little memory: give it 6 GB |

## What you learned

- The same image and the same smoke test run in Compose, on kind and in the cloud.
- Jobs and CronJobs carry the batch and MLOps work; a failed drift job is an alert.
- Default-deny NetworkPolicies make every allowed path a line someone reviewed.
