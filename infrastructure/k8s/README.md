# Kubernetes: the platform's workloads, the same on every cluster

```text
base/                    the workloads: four Deployments, a Job, four CronJobs, autoscalers,
                         disruption budgets, service accounts, default-deny NetworkPolicies
components/local-data/   Redis and PostgreSQL in the cluster (kind only)
components/local-model/  Ollama in the cluster, and the gateway switched to it
overlays/kind/           base + local data, one replica each (lab 7)
overlays/kind-with-model kind + Ollama
overlays/cloud-common/   External Secrets and the lake volume claim, shared by the clouds
overlays/aws|azure|gcp/  managed Redis and PostgreSQL, the lake bucket, Claude on the cloud's endpoint
```

| Object | What it runs |
|---|---|
| `Deployment/delay-service` | Consumes `flight-events`, keeps online features, scores (2 replicas, autoscaled) |
| `Deployment/recovery-optimiser` | Proposes aircraft swaps |
| `Deployment/llm-gateway` | Every GenAI call; the only pod allowed out on HTTPS |
| `Deployment/virtual-agent` | The customer agent and the claims review API |
| `Job/platform-init` | The lake and the first models, once |
| `CronJob/noshow-forecast` | Hourly no-show forecast |
| `CronJob/drift-check` | Daily drift check; a failed job is the alert |
| `CronJob/model-training` | Suspended: the MLOps pipeline starts it, inside the cluster, so data stays in the region |
| `CronJob/smoke-test` | Suspended: start it with `kubectl -n airline-ai create job smoke --from=cronjob/smoke-test` |

Every pod runs as a fixed non-root user with a read-only root filesystem, no privilege escalation,
all capabilities dropped, the RuntimeDefault seccomp profile, requests and limits, and no service
account token mounted. The namespace enforces the `restricted` Pod Security Standard. Services talk
plain HTTP inside the namespace; set `TLS_CERT_FILE`, `TLS_KEY_FILE` and `TLS_CA_FILE` (and `https://`
service URLs) to turn on TLS, as the gaps list in `architecture.md` says. Check it:

```bash
kubectl kustomize overlays/kind | python ../tools/check_manifests.py
```

**What is tested:** every overlay is rendered with kustomize, schema-checked with kubeconform for
Kubernetes 1.35, and checked against the rules above, on every pull request. The `ExternalSecret`
and `SecretStore` objects are custom resources, so kubeconform skips them. The images, Compose stack
and smoke test ran with Docker; the manifests have not yet been applied to a running cluster by the
repo's checks (lab 7 does that on your laptop).
