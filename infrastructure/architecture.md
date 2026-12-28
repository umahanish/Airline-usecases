# Architecture: the shared platform, four workloads, and the decisions behind them

[Infrastructure](README.md) · [Cloud map](cloud-map.md) · [Residency](residency.md) · [Sizing](sizing-and-cost.md) · [Labs](labs/README.md)

## The nine layers, and what builds each one here

[Section 14](../docs/14-shared-data-and-ai-platform.md) names nine platform layers. This table shows
the component that does each job in this module. The [cloud map](cloud-map.md) gives the managed
service for each on AWS, Azure and Google Cloud.

| Layer | Component here | File |
|---|---|---|
| 1 Ingestion and streaming | Redis Streams `flight-events`, with a consumer group and a dead-letter stream | [`replay.py`](app/airline_ai/replay.py), [`delay_service.py`](app/airline_ai/delay_service.py) |
| 2 Lakehouse and governance | The lake: `lake/flights`, `bookings`, `schedule`, `fleet`, `forecasts` (a volume locally, a bucket in the cloud) | [`synth.py`](app/airline_ai/synth.py) |
| 3 Feature store | One feature contract for training and serving, online features in Redis, range checks | [`features.py`](app/airline_ai/features.py) |
| 4 MLOps | Training with a money-based gate, a registry with lineage, stages, risk tiers, checksums and rollback, a drift monitor | [`train.py`](app/airline_ai/train.py), [`registry.py`](app/airline_ai/registry.py), [`drift.py`](app/airline_ai/drift.py) |
| 5 Optimisation services | The recovery optimiser: an assignment problem, solved exactly | [`optimiser.py`](app/airline_ai/optimiser.py) |
| 6 LLM gateway | Team budgets, PII redaction, injection screen, small/large routing, cache, output screen, logs with no raw text | [`gateway.py`](app/airline_ai/gateway.py) |
| 7 Retrieval and knowledge | Policy sections with revision dates, BM25 search, citations | [`retrieval.py`](app/airline_ai/retrieval.py), [`knowledge/`](app/knowledge/) |
| 8 Agent and tool layer | Read tools open, write tools create work for a person, never approve it | [`agent.py`](app/airline_ai/agent.py) |
| 9 Guardrails and evaluation | Gateway screens, grounding check, evaluation gates, drift checks, smoke test | [`gateway.py`](app/airline_ai/gateway.py), [`smoke_test.py`](app/smoke_test.py) |

## The platform at a glance

```mermaid
flowchart TB
    subgraph SRC["Sources (synthetic here)"]
      direction LR
      MOV["Movement messages"]:::data
      PNR["Bookings"]:::data
      POL["Policy documents"]:::data
    end
    subgraph PLAT["Shared data and AI platform"]
      direction LR
      ST["Event stream<br/>Redis Streams"]:::ai
      FS["Online features<br/>Redis"]:::ai
      LAKE["Lake + model registry<br/>bucket"]:::ai
      RET["Retrieval"]:::ai
      GW["LLM gateway"]:::ai
      OPS["Operational store<br/>PostgreSQL"]:::ai
    end
    subgraph WL["Workloads"]
      direction LR
      DS["Delay service"]:::biz
      RO["Recovery optimiser"]:::biz
      NS["No-show batch"]:::biz
      VA["Virtual agent"]:::biz
    end
    subgraph PPL["People decide"]
      direction LR
      OCC["Operations controller<br/>approves swaps"]:::rule
      RM["Revenue management<br/>sets overbooking"]:::rule
      CR["Customer relations<br/>reviews claims"]:::rule
    end
    LLM["Claude on Bedrock, Foundry or Vertex AI,<br/>or a local model"]:::kpi
    MOV --> ST
    PNR --> LAKE
    POL --> RET
    ST --> DS
    FS --> DS
    LAKE --> DS
    LAKE --> NS
    DS --> RO
    RET --> VA
    GW --> VA
    OPS --> VA
    GW -.-> LLM
    RO --> OCC
    NS --> RM
    VA --> CR
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

Arrows show what feeds what. The delay service also writes the online features it reads, the agent
asks the delay service for flight status, and the no-show forecast lands in PostgreSQL too; the
sequence diagrams below show those calls.

## Path 1: a late inbound aircraft, from event to proposal

```mermaid
sequenceDiagram
    autonumber
    participant M as Movement message
    participant S as flight-events stream
    participant D as Delay service
    participant F as Online features (Redis)
    participant O as Recovery optimiser
    participant C as Operations controller
    M->>S: XX112, inbound 95 min late, flow restriction
    S->>D: read by the consumer group (one pod per message)
    D->>D: range checks (bad event goes to dead-letter)
    D->>F: features:flight:XX112
    D->>D: production model v3, p = 0.86, above the alert threshold
    D->>S: delay-predictions, prediction:XX112
    O->>D: which flights are flagged now?
    O->>O: cost matrix: keep the aircraft, or swap to a spare that fits
    O-->>C: proposal: swap XX112 to the spare, saves about $20,000 (illustrative)
    C->>C: approves or not, and the crew system checks crew legality first
```

The model only says "likely late". The optimiser only proposes. A person decides, and the crew
system has the last word on crew rules. That is why the use case is Tier 4 here: if the optimiser
also assigned crew, it would be worker task allocation, a high-risk area under the EU AI Act, and it
would move to Tier 2 with bias tests, human review and a named approver in the registry.

## Path 2: a customer asks the virtual agent

```mermaid
sequenceDiagram
    autonumber
    participant U as Customer
    participant A as Virtual agent
    participant G as LLM gateway
    participant R as Retrieval
    participant P as PostgreSQL
    U->>A: "My bag wheel broke, can I claim?"
    A->>G: classify intent (small tier, team customer-support)
    G->>G: budget, redact, injection screen, cache
    G-->>A: claim
    A->>G: claim type (small tier)
    G-->>A: baggage
    A->>P: insert claim, status pending_review
    A->>R: which policy section applies?
    R-->>A: baggage#damaged-baggage (revision 2026-10-01)
    A-->>U: "I've opened claim 41. A member of our team reviews every claim. I can't approve payments myself."
    Note over A,P: A person approves or rejects in POST /claims/{id}/decision
```

For a policy question the agent sends the retrieved sections to the large tier and accepts the answer
only if it cites a section it was given. Otherwise it hands the customer to a person. Facts such as a
flight's status come from the delay service, never from the model.

## Architecture decision records

Each ADR is short on purpose: the decision, the reason, and what would change it.

**ADR-01 One platform, four workloads.** Build the shared layers once and prove them with one
workload of each kind: real-time ML, batch ML, GenAI and optimisation. *Why:* the map's own argument
is that the platform matters more than any single model. *Revisit:* when a Wave 2 use case needs a
layer none of these four uses (computer vision on turnaround video needs GPU nodes and a video store).

**ADR-02 No GPUs in the cluster.** The ML models are small gradient-boosted trees on CPU, and the
LLM is Claude through the cloud's own endpoint, called through the gateway. *Why:* GPUs cost money
every hour and nothing here needs one. *Revisit:* if residency rules forbid sending even redacted
text outside the country, self-host an open-weight model in-region with the blueprint's vLLM tier
(see [residency](residency.md)).

**ADR-03 Redis Streams for events.** One Redis gives the class the event stream, the online feature
store, the gateway's counters and its cache. *Why:* fewer moving parts to learn, and the managed Redis
on every cloud supports streams. *Revisit:* move ingestion to a Kafka-compatible service (Amazon MSK,
Event Hubs, Managed Service for Apache Kafka or Pub/Sub) when you need days of replay, many
consumers across teams, or bag scans at airport scale. The consumer group code maps one to one.

**ADR-04 Keyword retrieval in memory.** Eleven policy sections fit in memory and BM25 is easy to
explain and test. *Revisit:* at thousands of manuals and contracts, use a managed search with vectors
and document-level access control (Amazon OpenSearch, Azure AI Search, Vertex AI Search). Keep the
interface and the citation rule.

**ADR-05 One image, many services.** Every service runs from one image with a different command.
*Why:* one build for a class. *Revisit before production:* one image per service, so each has its own
dependencies, scan results, release cadence and rollback.

**ADR-06 The lake is a bucket, mounted as a volume.** The cloud overlays mount the lake bucket with
the cloud's CSI driver (Mountpoint for Amazon S3, Azure Blob CSI, Cloud Storage FUSE), so the code is
the same on a laptop and in the cloud. On AWS and Google Cloud each pod uses its own identity, so the
services can read and only the ML jobs can write. On Azure the mount uses the nodes' identity, so every
pod on those nodes shares it. *Revisit:* have services download only the production model artefact at
start-up (smaller blast radius, faster starts), and keep the mount for the batch jobs.

**ADR-07 Secrets never pass through Git or Terraform state.** Terraform makes the secret entries; you
set the values from your terminal; External Secrets copies them into the cluster. Database passwords
are write-only arguments (RDS manages its own). *Known gap:* the Redis connections use TLS plus a
network rule (ElastiCache) or an access key (Azure Managed Redis, Memorystore AUTH). Before
production, move to IAM or Entra ID authentication for Redis.

## Gaps before production

The labs stop short of these on purpose. Each is a good drill question.

- **Sign-in in front of the agent:** customer identity (OIDC), a web application firewall, rate limits per customer. The review queue (`/claims`) needs staff sign-in and roles.
- **Real ingestion:** movement messages, schedule changes and bag scans arrive from operational systems through a streaming service with schemas and replay (ADR-03).
- **Data products with owners:** the lake here is files. In production each data product (flight, passenger journey, member) has an owner, a schema, quality checks, lineage and PII tags in a catalogue.
- **Evaluation sets for the agent:** golden questions, red-team prompts and grounding scores run before every prompt or model change, as in the blueprint's eval gate.
- **Observability:** traces per turn, SLOs with burn-rate alerts, cost per conversation on a dashboard.
- **Model endpoint privacy:** private endpoints to the model service, and the residency decision in an ADR signed by the privacy officer.
- **Disaster recovery:** backups are on; a tested restore and a second region are not.
- **TLS between services (decided Dec 28, 2026: optional for the labs):** inside the cluster the services talk plain HTTP behind default-deny network policies, so the labs need no certificates. SonarCloud reports this as a plain-HTTP finding on `airline_ai/web.py`; it is accepted in SonarCloud for that reason. Each service turns on TLS when `TLS_CERT_FILE` and `TLS_KEY_FILE` are set (clients check it against `TLS_CA_FILE`); in production, mount certificates from cert-manager or let a service mesh add mutual TLS.
