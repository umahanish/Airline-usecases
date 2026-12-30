# 10. Corporate: HR, legal, procurement, safety and compliance

[← Crew management](09-crew-management.md) · [Index](../README.md) · [Digital and e-commerce →](11-digital-and-e-commerce.md)

Corporate functions hire and train people, manage contracts and suppliers, run the safety management system (SMS) and keep the airline compliant. They hold less operational data but a lot of documents, which makes them natural GenAI territory and natural high-risk territory for people decisions.

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Safety report analytics | Emerging | 1 |
| UC2 | Contract review and obligation tracking (legal and procurement) | Proven | 2 |
| UC3 | Spend analytics and supplier risk | Proven | 3 |
| UC4 | HR knowledge assistant and policy search | Proven | 2 |
| UC5 | Recruitment screening and training analytics | Emerging | 3 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | · | UC2, UC4 | UC3 |
| **Emerging** | UC1 | · | UC5 |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* Use cases grouped by function and coloured by risk tier, because corporate work is document-heavy (GenAI territory) and holds the people decisions (high-risk territory).

```mermaid
flowchart TD
    subgraph T1["Tier 1: safety-related, human always decides"]
      U1["UC1: Safety report analytics<br/>(safety and compliance)"]:::t1
    end
    subgraph T2["Tier 2: people decisions, EU AI Act high-risk"]
      U5["UC5: Recruitment screening and training analytics<br/>(HR): bias tests, human review, logging"]:::t2
    end
    subgraph T4["Tier 4: internal productivity"]
      U2["UC2: Contract review and obligation tracking<br/>(legal and procurement)"]:::t4
      U3["UC3: Spend analytics and supplier risk<br/>(procurement)"]:::t4
      U4["UC4: HR knowledge assistant and policy search<br/>(HR)"]:::t4
    end
    T1 ~~~ T2 ~~~ T4
    style T1 fill:#ffffff,stroke:#c5221f
    style T2 fill:#ffffff,stroke:#b06000
    style T4 fill:#ffffff,stroke:#137333
    DOC["Document-heavy work: natural GenAI territory"]:::biz -.-> U2
    DOC -.-> U4
    PPL["People decisions: high-risk territory"]:::rule -.-> U5
    classDef t1 fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef t2 fill:#fef7e0,stroke:#b06000,color:#3b2500
    classDef t4 fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** red = Tier 1 safety-related, amber = Tier 2 people decisions and EU AI Act high-risk, green = Tier 4 internal productivity. Tiers come from the governance model in [section 14](14-shared-data-and-ai-platform.md); placing each use case in a tier is my judgment, not the guide's.

## Flagship pattern: UC5 Recruitment screening: controls before go-live

```mermaid
flowchart TD
    AP["Applications and assessments"]:::data --> MR["Matching and ranking models"]:::ai
    MR --> BT["Bias testing and audit"]:::rule
    BT --> HD["Human makes the decision"]:::rule
    HD --> CN["Candidate is told AI was used"]:::rule
    HD --> LG["Logging and an appeal route"]:::rule
    LG --> K["Time to hire, with fair outcomes"]:::kpi
    LAW["EU AI Act Annex III lists recruitment as high-risk (source).<br/>Treat it as high risk everywhere. Do the governance first: Wave 3."]:::rule -.- MR
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/10-uc1-safety-report-analytics.md) · [UC2](../flows/use-cases/10-uc2-contract-review-and-obligation-tracking.md) · [UC3](../flows/use-cases/10-uc3-spend-analytics-and-supplier-risk.md) · [UC4](../flows/use-cases/10-uc4-hr-knowledge-assistant-and-policy-search.md) · [UC5](../flows/use-cases/10-uc5-recruitment-screening-and-training-analytics.md) · [interactive explorer](../flows/index.html#10-uc1)

### UC1. Safety report analytics

- **Problem and KPI:** thousands of free-text safety and occurrence reports. Moves time to spot an emerging hazard.
- **Technique:** NLP classification and clustering of reports to hazard taxonomies, trend alerts, LLM summaries for the safety review board.
- **Data:** occurrence and hazard reports, flight data monitoring events, audit findings.
- **Build vs buy:** build on your platform; reports are confidential.
- **Risk and rules:** just-culture confidentiality; reporter identity protected; regulator reporting duties stay human.
- **Maturity / priority:** Emerging. Wave 1.

### UC2. Contract review and obligation tracking (legal and procurement)

- **Problem and KPI:** missed renewal dates and penalty clauses in handling, fuel, airport and leasing contracts. Moves leakage and renewal savings.
- **Technique:** LLM extraction of clauses, dates and service levels into a register; RAG for questions.
- **Data:** contracts, amendments, supplier performance data.
- **Build vs buy:** buy a contract AI tool or build on the gateway.
- **Risk and rules:** legal privilege; keep inside the company boundary; lawyer signs off.
- **Maturity / priority:** Proven. Wave 2.

### UC3. Spend analytics and supplier risk

- **Problem and KPI:** fragmented spend and supplier failure. Moves savings and supply disruptions.
- **Technique:** classification of spend lines, anomaly detection, news-based supplier risk signals.
- **Data:** purchase orders, invoices, supplier master, external risk feeds.
- **Build vs buy:** buy.
- **Risk and rules:** low.
- **Maturity / priority:** Proven. Wave 3.

### UC4. HR knowledge assistant and policy search

- **Problem and KPI:** staff ask HR the same policy questions. Moves HR ticket volume.
- **Technique:** RAG over HR policies with role-based access.
- **Data:** policies, benefits documents, employee’s own records via API.
- **Build vs buy:** often bought with the HR suite.
- **Risk and rules:** personal data access control; PDPPL.
- **Maturity / priority:** Proven. Wave 2.

### UC5. Recruitment screening and training analytics

- **Problem and KPI:** high volume of cabin crew and ground applications; pilot training gaps. Moves time to hire and training pass rates.
- **Technique:** matching and ranking models; training data analytics.
- **Data:** applications, assessments, training records.
- **Build vs buy:** buy with care.
- **Risk and rules:** recruitment is an EU AI Act Annex III high-risk use ([Annex III, source](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3)); bias testing, human decision, candidate notice. Treat as high risk everywhere, not only in the EU.
- **Maturity / priority:** Emerging. Wave 3 (do the governance first).

## Interview angle

the Chief People Officer wants AI to shortlist cabin crew. List the controls you would require before go-live (bias audit, human review, logging, appeal), and name which laws apply to a Doha-based airline hiring EU residents.

---
[← Crew management](09-crew-management.md) · [Index](../README.md) · [Digital and e-commerce →](11-digital-and-e-commerce.md)
