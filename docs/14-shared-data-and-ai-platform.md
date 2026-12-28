# 14. Shared data and AI platform

[← Data and analytics office](13-data-and-analytics-office.md) · [Index](../README.md) · [Cross-line chains →](15-cross-line-chains.md)

All 65 use cases above run on one platform, not 13 separate ones. Most of them reuse the same five data products, so the platform decision matters more than any single model. This section is my reference design, not a description of any airline’s estate.
**Core data products** (each owned by one line, published for all):
- **Flight and schedule** (operations): legs, movements, delays and causes, turnaround events.
- **Aircraft and maintenance** (engineering): tail status, faults, sensor features, parts.
- **Crew** (crew management): rosters, legality, qualifications. Restricted access.
- **Passenger journey** (commercial and digital): PNRs, tickets, orders, check-in, bags, contacts. Personal data, consent tags attached.
- **Member and offer** (loyalty and commercial): tiers, earn and burn, offers shown and taken.
![Shared data and AI platform layers](../assets/platform-layers.svg)

**Platform layers, bottom to top:**
1. **Ingestion and streaming:** event streaming for movement messages, bag scans and booking changes; batch loads for finance and HR. Disruption use cases need seconds, not nightly loads.
2. **Lakehouse and governance:** one storage layer with a catalogue, lineage, PII tagging, data residency controls (what must stay in Qatar, what EU data may leave the EU) and row-level security.
3. **Feature store:** shared, versioned features such as “minutes late inbound”, “connection buffer” and “member value”, served the same way in training and in live scoring. This stops five teams computing “delay” five different ways.
4. **MLOps:** experiment tracking, model registry, CI/CD for models, shadow and canary releases, and monitoring for data drift, prediction drift and business KPI drift. Every model has an owner, a retraining trigger and a rollback plan.
5. **Optimisation services:** solvers for crew, aircraft and pallet problems run as services next to ML, not inside it.
6. **LLM gateway:** one entry point for every GenAI use case. It handles model routing (small model for classification, large model for reasoning), prompt and response logging, cost limits per team, PII redaction before text leaves the boundary, and caching.
7. **Retrieval and knowledge layer:** indexed manuals, policies, contracts and regulations with document-level access control and revision dates, so a RAG answer can say which revision it used.
8. **Agent and tool layer:** approved tools (read flight status, quote a re-booking, create a ticket) with scopes. Read tools are open; write tools need a human approval step or a hard business rule.
9. **Guardrails and evaluation:** input and output filters, grounding checks, test sets per use case, red-team suites, and an evaluation run before every model or prompt change.
**Governance model:**

How a new use case lands in a risk tier (the tiers are the guide's; the question order is mine):

```mermaid
flowchart TD
    UC["New AI use case"]:::ai --> Q1{"Touches flight safety<br/>or airworthiness?"}:::biz
    Q1 -->|"yes"| T1["Tier 1: EASA and QCAA oversight,<br/>human always decides"]:::rule
    Q1 -->|"no"| Q2{"People decisions or an<br/>EU AI Act high-risk area?"}:::biz
    Q2 -->|"yes"| T2["Tier 2: bias tests, human review, logging"]:::rule
    Q2 -->|"no"| Q3{"Customer-facing GenAI?"}:::biz
    Q3 -->|"yes"| T3["Tier 3: guardrails, disclosure"]:::ai
    Q3 -->|"no"| T4["Tier 4: internal productivity"]:::kpi
    T1 --> MR["Model risk review board approves<br/>Tier 1 and 2 before go-live"]:::rule
    T2 --> MR
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

- **AI register:** every use case listed with owner, purpose, data used, risk class and approval date.
- **Risk tiers:** Tier 1 safety-related (EASA and QCAA oversight, human always decides), Tier 2 people decisions and EU AI Act high-risk areas (bias tests, human review, logging), Tier 3 customer-facing GenAI (guardrails, disclosure), Tier 4 internal productivity.
- **Privacy by design:** PDPPL and GDPR impact assessment for any personal data; data minimisation; retention limits on transcripts and images.
- **Model risk review:** a small board (data, legal, security, the business owner) approves Tier 1 and 2 before go-live.
**Built as working infrastructure:** the [infrastructure](../infrastructure/README.md) folder runs
these layers with four first-wave workloads, on a laptop, on Kubernetes, and on AWS, Azure or Google Cloud.

## Interview angle

 explain drift with an airline example in under a minute. For instance, a no-show model trained before a new low-cost competitor entered the route, or a delay model after a new runway opened. Say which monitor fires first and what you do next.

---
[← Data and analytics office](13-data-and-analytics-office.md) · [Index](../README.md) · [Cross-line chains →](15-cross-line-chains.md)
