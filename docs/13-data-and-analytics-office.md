# 13. Data and analytics office

[← Loyalty](12-loyalty.md) · [Index](../README.md) · [Shared data and AI platform →](14-shared-data-and-ai-platform.md)

The data office (often under a Chief Data Officer) owns data governance, the shared platform, master data such as customer and aircraft records, and the self-service analytics that every other line uses. Its use cases make the other twelve sections possible rather than earning money directly, so its KPIs are speed, trust and reuse.

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Customer 360 and identity resolution | Proven | 1 |
| UC2 | Data quality monitoring | Proven | 1 |
| UC3 | Natural-language analytics (text-to-SQL) | Emerging | 2 |
| UC4 | Metadata, lineage and catalogue enrichment | Emerging | 2 |
| UC5 | Synthetic and privacy-preserving data | Emerging | 3 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1, UC2 | · | · |
| **Emerging** | · | UC3, UC4 | UC5 |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* A layered flow from source records to trusted answers, because this line's use cases make the other twelve possible.

```mermaid
flowchart TD
    SRC["PNRs, loyalty profiles,<br/>web accounts, contact records"]:::data --> U1["UC1: Customer 360 and identity resolution"]:::ai
    U1 --> DP["Governed data products"]:::biz
    U2["UC2: Data quality monitoring"]:::ai -.-> DP
    U4["UC4: Metadata, lineage and<br/>catalogue enrichment"]:::ai -.-> DP
    DP --> SL["Governed semantic layer"]:::biz
    SL --> U3["UC3: Natural-language analytics<br/>(text-to-SQL)"]:::ai --> MG["Managers get answers"]:::kpi
    DP --> OL["The other twelve lines' models"]:::kpi
    U5["UC5: Synthetic and privacy-preserving data"]:::ai --> VT["Vendors and test teams"]:::biz
    PL["Purpose limitation and cross-border transfer rules<br/>(PDPPL, GDPR); data steward sign-off"]:::rule -.- DP
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC3 Natural-language analytics (text-to-SQL)

```mermaid
flowchart TD
    D["<b>Data</b><br/>• Semantic model<br/>• Business glossary<br/>• Data catalogue"]:::data --> M["<b>Technique</b><br/>LLM writes the query over a governed semantic layer,<br/>not raw tables, with query logging"]:::ai
    M --> O["<b>Output</b><br/>An answer with its query"]:::ai
    O --> H["<b>Decision</b><br/>Row-level security still applies"]:::rule
    H --> K["<b>KPI that moves</b><br/>Time to insight and analyst backlog"]:::kpi
    G["<b>Guard rail</b><br/>A wrong number presented confidently<br/>is the main risk"]:::rule -.- H
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/13-uc1-customer-360-and-identity-resolution.md) · [UC2](../flows/use-cases/13-uc2-data-quality-monitoring.md) · [UC3](../flows/use-cases/13-uc3-natural-language-analytics-text-to-sql.md) · [UC4](../flows/use-cases/13-uc4-metadata-lineage-and-catalogue-enrichment.md) · [UC5](../flows/use-cases/13-uc5-synthetic-and-privacy-preserving-data.md) · [interactive explorer](../flows/index.html#13-uc1)

### UC1. Customer 360 and identity resolution

- **Problem and KPI:** the same person appears as five records across booking, loyalty and support. Moves match rate and personalisation reach.
- **Technique:** probabilistic record matching (entity resolution) with ML.
- **Data:** PNRs, loyalty profiles, web accounts, contact records.
- **Build vs buy:** buy a customer data platform or build on the lakehouse.
- **Risk and rules:** purpose limitation under PDPPL and GDPR; cross-border transfer rules for data leaving Qatar or the EU.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Data quality monitoring

- **Problem and KPI:** broken feeds silently corrupt models. Moves incidents caught before users see them.
- **Technique:** anomaly detection on volumes, schemas and distributions per data product.
- **Data:** pipeline metadata and samples.
- **Build vs buy:** buy observability tooling.
- **Risk and rules:** low.
- **Maturity / priority:** Proven. Wave 1.

### UC3. Natural-language analytics (text-to-SQL)

- **Problem and KPI:** managers wait days for a report. Moves time to insight and analyst backlog.
- **Technique:** LLM over a governed semantic layer, not raw tables, with query logging.
- **Data:** semantic model, business glossary, data catalogue.
- **Build vs buy:** buy the BI assistant or build on the gateway.
- **Risk and rules:** row-level security must hold; a wrong number presented confidently is the main risk.
- **Maturity / priority:** Emerging. Wave 2.

### UC4. Metadata, lineage and catalogue enrichment

- **Problem and KPI:** nobody knows which table is the truth. Moves data product reuse.
- **Technique:** LLM-generated descriptions and PII tagging, reviewed by data stewards.
- **Data:** schemas, lineage, query logs.
- **Build vs buy:** buy catalogue tooling.
- **Risk and rules:** PII classification errors; steward sign-off.
- **Maturity / priority:** Emerging. Wave 2.

### UC5. Synthetic and privacy-preserving data

- **Problem and KPI:** vendors and test teams need realistic passenger data. Moves time to start a project without exposing real data.
- **Technique:** synthetic data generation and masking.
- **Data:** production schemas and distributions.
- **Build vs buy:** buy.
- **Risk and rules:** re-identification risk; validate before sharing.
- **Maturity / priority:** Emerging. Wave 3.

## Interview angle

a common view in the industry is that AI programmes stall on data, not models. Prepare a two-minute answer on what you would fix first in a new airline’s data estate and how you would show progress in 90 days.

---
[← Loyalty](12-loyalty.md) · [Index](../README.md) · [Shared data and AI platform →](14-shared-data-and-ai-platform.md)
