# Labs: the airline AI platform, from your laptop to one cloud

[Infrastructure](../README.md) · [Architecture](../architecture.md) · [Cloud map](../cloud-map.md)

Nine hands-on labs and a setup page. Each lab is a numbered list of commands for **Windows
(PowerShell)** and **Mac/Linux**, what you should see, a **check it worked** list and an **if it
fails** table, so a learner can work through them alone and a trainer can run them in class.

Labs 1 to 7 are **free** and need no cloud account and no API key. Only lab 8 uses a cloud account,
and it ends with removing everything again.

| Lab | You build or prove | Where | Cost | Time |
|---|---|---|---|---|
| [0 Set up your laptop](00-setup.md) | Docker, Git, Python, and optionally Ollama, kind and Terraform | Laptop | Free | 30 to 60 min |
| [1 Run the platform locally](lab-1-run-the-platform.md) | Redis, PostgreSQL and four services in Docker Compose; the 16-check smoke test | Laptop | Free | 30 min |
| [2 Train, gate and register the models](lab-2-train-gate-register.md) | Delay and no-show models, errors turned into money, a gate, a registry with lineage, promotion and rollback | Laptop | Free | 45 min |
| [3 Stream flight events, score them live](lab-3-stream-and-score.md) | Events through a consumer group, online features, a dead-letter stream, a hot model reload | Laptop | Free | 30 min |
| [4 Recover from a disruption](lab-4-recovery-optimiser.md) | The optimiser's swap proposal, its cost matrix, and why a person approves | Laptop | Free | 30 min |
| [5 The GenAI agent behind a gateway](lab-5-genai-agent.md) | Intent routing, a grounded answer with a source, a claim for review, budgets, redaction, an injection test; then a real local model | Laptop | Free | 60 min |
| [6 Drift and retraining](lab-6-drift-and-retrain.md) | A new runway (data drift) and a new competitor (concept drift); which monitor fires; retrain and promote | Laptop | Free | 45 min |
| [7 The same platform on Kubernetes](lab-7-kubernetes-kind.md) | kind, the overlays, NetworkPolicies, Jobs and CronJobs, the smoke test in the cluster | Laptop | Free | 60 min |
| [8 Deploy to AWS, Azure or Google Cloud](lab-8-deploy-to-cloud.md) | Terraform plan and apply, External Secrets, the cloud overlay, the smoke test, the teardown | Your cloud | **Costs money** while it exists | 2 to 3 hours |
| [9 Architect review](lab-9-architect-review.md) | Defend the design like a hiring panel: residency ADR, sizing, cost per conversation, risk tiers | Paper or whiteboard | Free | 60 min |

```mermaid
flowchart LR
    L0[0 Setup] --> L1[1 Platform<br/>in Compose]
    L1 --> L2[2 Models<br/>gate + registry]
    L2 --> L3[3 Streaming]
    L3 --> L4[4 Optimiser]
    L2 --> L5[5 GenAI agent]
    L2 --> L6[6 Drift]
    L4 --> L7[7 kind]
    L5 --> L7
    L6 --> L7
    L7 --> L8[8 Cloud]
    L8 --> L9[9 Review]
```

## How the labs map to the platform layers

| Layer (section 14) | Lab |
|---|---|
| 1 Ingestion and streaming | 3 |
| 2 Lakehouse and governance | 1, 8 |
| 3 Feature store | 2, 3 |
| 4 MLOps | 2, 6 |
| 5 Optimisation services | 4 |
| 6 LLM gateway | 5 |
| 7 Retrieval and knowledge | 5 |
| 8 Agent and tool layer | 5 |
| 9 Guardrails and evaluation | 2, 5, 6 |

## For the trainer

- Labs 1 to 4 fit one three-hour session; 5 and 6 a second; 7 and 9 a third. Lab 8 is best as a
  demonstration by the trainer in one cloud, with the teardown at the end of the same session.
- Every lab works with the offline model. Ask learners with 8 GB of free memory to try lab 5, part B,
  with Ollama; the others can pair with them.
- Lab 9 uses the drills in [section 17](../../docs/17-case-drills.md). Score answers on the reasoning
  out loud, not on the numbers.
