# Infrastructure setup: the airline AI platform on your laptop, AWS, Azure or Google Cloud

The use case map in this repo says *what* AI can do across 13 lines of business. This module builds
*where it runs*: the shared data and AI platform from [section 14](../docs/14-shared-data-and-ai-platform.md),
with four first-wave workloads on it, as working code, Terraform for three clouds, Kubernetes files,
three delivery pipelines, and a setup page plus nine step-by-step labs.

It follows the same approach and quality bar as the Production LLM Blueprint in the
[Agentic System Design](https://github.com/umahanish/Agentic-System-Design) repo (production-llm-blueprint):
everything runs offline first, the cloud steps are written down but cost money only when you run them,
and every example number is marked **illustrative**. All data is synthetic, and the policies are fictional.

```mermaid
flowchart LR
    L1["Lab 1-2<br/>platform + models<br/>on your laptop"]:::kpi --> L3["Lab 3-4<br/>streaming + optimiser"]:::kpi
    L3 --> L5["Lab 5<br/>GenAI agent<br/>local model"]:::kpi
    L5 --> L6["Lab 6<br/>drift + retrain"]:::kpi
    L6 --> L7["Lab 7<br/>kind cluster<br/>(free)"]:::kpi
    L7 --> L8["Lab 8<br/>one cloud<br/>(costs money)"]:::rule
    L8 --> L9["Lab 9<br/>architect review"]:::ai
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
```

## What I chose to build, and why

The map has 65 use cases. A platform is proven by a few that stress it in different ways, so this
module builds the shared platform plus one workload of each kind the platform has to serve:

| Workload | Kind | Line of business | Why this one |
|---|---|---|---|
| **Delay and disruption prediction** | Classic ML, real time (streaming, online features) | 1 Operations | Wave 1. Feeds almost every other line, so it proves the event stream and the feature store |
| **No-show forecasting** | Classic ML, batch | 5 Commercial, 4 Catering | Wave 1. One model, two consumers (overbooking and meals): proves reuse through the registry |
| **Virtual agent with tool calls, plus claim triage** | GenAI: gateway, retrieval, tools, guardrails, human review | 8 Customer support | Wave 1 and Tier 3. Proves the LLM gateway and the "write tools need a person" rule |
| **Disruption recovery optimisation** | Operations research (a solver service) | 1 Operations | Wave 2, added because the platform has an optimisation layer that no Wave 1 item uses. It consumes the delay predictions |

Two Wave 1 items are **bought, not built**: predictive maintenance (the map says "bought then
extended") and document AI for invoices and cargo paperwork. They appear in the [cloud map](cloud-map.md)
as managed services, with no code here.

## The pages

| Page | What it gives you |
|---|---|
| [Architecture](architecture.md) | The platform's nine layers mapped to the components, two request paths end to end, seven architecture decision records (ADRs) and the gaps before production |
| [Cloud map](cloud-map.md) | Every platform layer on your laptop, AWS, Azure and Google Cloud, plus the bought services |
| [Data residency in Qatar](residency.md) | Which region each cloud offers, what PDPPL means for each store, and where the model calls actually run |
| [Sizing and cost](sizing-and-cost.md) | From departures and conversations to pods, tokens and money, with a tool you can rerun with your own numbers |
| [Labs](labs/README.md) | A setup page and nine labs, Windows and Mac/Linux, each with steps, what you should see, a check and what to do if it fails |

## Files

| Folder | What it is | Tested here? |
|---|---|---|
| [`app/`](app/) | The platform services in Python: delay service, no-show batch job, recovery optimiser, LLM gateway, virtual agent, drift monitor, model registry, synthetic data, smoke test | 29 unit tests offline; the whole stack ran in Docker Compose and passed the 16-check smoke test with the offline model |
| [`k8s/`](k8s/README.md) | Kustomize base and overlays: kind (with optional Ollama), AWS, Azure, Google Cloud | Every overlay rendered, schema-checked with kubeconform, and checked against the platform rules. Not applied to a running cluster |
| [`terraform/`](terraform/README.md) | One root per cloud: network, Kubernetes, registry, key, lake bucket with access logs, managed Redis and PostgreSQL, workload identities, budget | `terraform fmt` and `terraform validate` pass on all three. Never applied |
| [`pipelines/`](pipelines/README.md) | Three GitHub Actions pipelines (IaC, MLOps, app deploy), kept here so they do not run until you copy them | YAML parsed only: they need your cloud accounts |
| [`tools/`](tools/) | The manifest rule check and the sizing tool | Yes |

The repo's own check, `.github/workflows/infrastructure-checks.yml`, runs the unit tests, the Compose
smoke test, `terraform validate` and the manifest checks on every pull request that touches this folder.

## Quick start (offline, free)

```bash
cd infrastructure/app
cp .env.example .env                       # then put a password after POSTGRES_PASSWORD=
docker compose up --build -d --wait        # Redis, PostgreSQL, the first models, four services
docker compose run --rm smoke              # 16 checks: every part can reach the parts it needs
docker compose run --rm replay             # send flight events with 6 disrupted flights
curl -s localhost:8082/plan/auto           # the recovery optimiser's proposal
curl -s localhost:8080/chat -d '{"session_id":"me","message":"What is the baggage allowance on a saver fare?"}'
```

No model download is needed: the gateway's offline provider follows the same prompts, so every path
runs. [Lab 5](labs/lab-5-genai-agent.md) switches it to a real local model with Ollama.

## Learning objectives

By the end, a learner can:

1. Explain why one shared platform beats 13 separate ones, and point to the component that does each
   of the nine layers.
2. Run classic ML, optimisation and GenAI workloads side by side on one platform, and say what each
   needs from it (streams, features, a registry, a solver, a gateway).
3. Turn model errors into money, gate a model on it, and promote it with lineage and a rollback.
4. Spot data drift and concept drift, and tell which monitor fires first for an airline change.
5. Put a GenAI agent behind a gateway with budgets, redaction, routing, caching, grounding checks and
   a human step for every write.
6. Choose regions, stores and model endpoints for Qatar's data protection law, and write the ADR.
7. Build the same platform on AWS, Azure or Google Cloud with Terraform and Kubernetes, with
   workload identity and no keys, and tear it down the same day.
8. Size the platform from business volumes to pods, tokens and a monthly bill.

This is teaching material. A real deployment needs the airline's own security, legal, privacy and
safety reviews, and its regulators' rules.
