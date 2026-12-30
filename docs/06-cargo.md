# 6. Cargo

[← Commercial](05-commercial.md) · [Index](../README.md) · [Finance →](07-finance.md)

Cargo sells belly and freighter capacity, accepts shipments at the warehouse, builds pallets (ULDs), handles special cargo such as dangerous goods, pharma and live animals, and settles with forwarders. In March 2026 IATA launched an AI assistant for its Dangerous Goods Regulations and Cargo Handling Manual, an Air Cargo AI Excellence Hub, and a proof of concept on AI agents for interline cargo bookings and disruptions ([IATA press release, 11 March 2026, source](https://www.iata.org/en/pressroom/2026-releases/2026-03-11-01/)).

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Cargo capacity and demand forecasting | Proven | 1 |
| UC2 | Cargo dynamic pricing and spot quotes | Emerging | 2 |
| UC3 | Document and declaration extraction | Proven | 1 |
| UC4 | Dangerous goods and special cargo checks | Emerging | 2 |
| UC5 | ULD build-up optimisation | Emerging | 3 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1, UC3 | · | · |
| **Emerging** | · | UC2, UC4 | UC5 |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* The shipment journey from quote to settlement, with each use case at the step it speeds up or protects.

```mermaid
flowchart TD
    Q["Quote and sell belly<br/>and freighter capacity"]:::biz --> AC["Accept the shipment<br/>at the warehouse"]:::biz
    AC --> SC["Special cargo checks:<br/>dangerous goods, pharma, live animals"]:::biz
    SC --> ULD["Build pallets (ULDs)"]:::biz --> LD["Load"]:::biz --> ST["Settle with forwarders"]:::biz
    U1["UC1: Capacity and demand forecast,<br/>payload left after passengers, bags, fuel"]:::ai -.-> Q
    U2["UC2: Dynamic pricing and spot quotes"]:::ai -.-> Q
    U3["UC3: Document and declaration extraction"]:::ai -.-> AC
    U4["UC4: Dangerous goods and special cargo checks"]:::ai -.-> SC
    U5["UC5: ULD build-up optimisation"]:::ai -.-> ULD
    TP["A trained person approves acceptance.<br/>Load limits and centre of gravity are safety constraints."]:::rule -.- SC
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC4 Dangerous goods checks: rules, classifier and RAG together

```mermaid
flowchart TD
    IN["Shipment description and DG declaration"]:::data --> RE["Rules engine:<br/>the regulation is rules"]:::ai
    IN --> CL["Small NLP classifier:<br/>flags suspicious commodity descriptions"]:::ai
    ST["Staff question"]:::data --> RAG["RAG over the IATA DGR<br/>(IATA assistant for lookup)"]:::ai
    RE --> P["Trained person decides acceptance"]:::rule
    CL --> P
    RAG -.-> P
    P --> K["Screening time and safety events"]:::kpi
    NO["Why not fine-tuning: the regulation<br/>changes every year"]:::rule -.- RE
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/06-uc1-cargo-capacity-and-demand-forecasting.md) · [UC2](../flows/use-cases/06-uc2-cargo-dynamic-pricing-and-spot-quotes.md) · [UC3](../flows/use-cases/06-uc3-document-and-declaration-extraction.md) · [UC4](../flows/use-cases/06-uc4-dangerous-goods-and-special-cargo-checks.md) · [UC5](../flows/use-cases/06-uc5-uld-build-up-optimisation.md) · [interactive explorer](../flows/index.html#06-uc1)

### UC1. Cargo capacity and demand forecasting

- **Problem and KPI:** belly space unknown until passengers and bags are loaded. Moves cargo load factor and offloads.
- **Technique:** forecast of available payload per flight (after passengers, bags, fuel) plus cargo demand by lane.
- **Data:** passenger forecasts, bag weights, fuel plans, booking history by lane and commodity.
- **Build vs buy:** build; it reuses passenger and ops forecasts.
- **Risk and rules:** low.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Cargo dynamic pricing and spot quotes

- **Problem and KPI:** slow manual quotes lose spot business. Moves yield per kg and quote win rate.
- **Technique:** win-probability model plus price optimisation for instant quotes on digital booking channels.
- **Data:** quote history, win and loss, competitor rates where available, capacity forecast.
- **Build vs buy:** build the pricing model, buy or join the booking marketplaces.
- **Risk and rules:** competition law on rates.
- **Maturity / priority:** Emerging. Wave 2.

### UC3. Document and declaration extraction

- **Problem and KPI:** air waybills, invoices and customs forms typed by hand. Moves acceptance time and data errors.
- **Technique:** document AI (OCR plus LLM extraction) into structured fields, with confidence scores and human review below a threshold.
- **Data:** scanned and emailed documents, booking records.
- **Build vs buy:** buy document AI, build the validation rules.
- **Risk and rules:** customs and security filing accuracy; a wrong field can hold a shipment.
- **Maturity / priority:** Proven. Wave 1.

### UC4. Dangerous goods and special cargo checks

- **Problem and KPI:** misdeclared dangerous goods are a flight safety risk. Moves screening time and safety events.
- **Technique:** rules engine first (the regulation is rules), with NLP to flag suspicious commodity descriptions and RAG for staff questions.
- **Data:** shipment descriptions, DG declarations, the IATA DGR.
- **Build vs buy:** use the IATA assistant for lookup; build the description-risk flag.
- **Risk and rules:** safety critical. The LLM never approves acceptance; a trained person does.
- **Maturity / priority:** Emerging. Wave 2.

### UC5. ULD build-up optimisation

- **Problem and KPI:** wasted volume on pallets. Moves revenue per flight and handling time.
- **Technique:** 3D bin-packing optimisation with weight and balance constraints.
- **Data:** piece dimensions and weights, ULD types, aircraft limits.
- **Build vs buy:** buy.
- **Risk and rules:** load limits and centre of gravity are safety constraints.
- **Maturity / priority:** Emerging. Wave 3.

## Interview angle

for the DG flag, is this a job for fine-tuning, RAG or rules? Answer: rules for the regulation, RAG for staff questions, a small classifier for risky descriptions. Say why fine-tuning on a regulation that changes every year is a poor fit.

---
[← Commercial](05-commercial.md) · [Index](../README.md) · [Finance →](07-finance.md)
