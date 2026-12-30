# 5. Commercial: revenue management, pricing and network

[← Catering](04-catering.md) · [Index](../README.md) · [Cargo →](06-cargo.md)

Commercial decides where to fly, when, with what aircraft, and at what price. Network planning sets the schedule a season ahead; revenue management (RM) controls seat inventory and price every day; sales and distribution sell through direct, agency and NDC channels. IATA describes a shift away from static fare filings and booking classes toward offers and orders, with continuous pricing and dynamic bundling ([IATA Dynamic Offers, source](https://www.iata.org/en/programs/airline-distribution/retailing/dynamic-offers/)).

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Demand forecasting for revenue management | Proven | 1 |
| UC2 | Continuous and dynamic pricing | Emerging | 2 |
| UC3 | No-show and overbooking model | Proven | 1 |
| UC4 | Ancillary offer and bundle personalisation | Proven | 1 |
| UC5 | Network and schedule planning simulation | Proven | 2 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1, UC3, UC4 | UC5 | · |
| **Emerging** | · | UC2 | · |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* Planning horizons, from a season ahead to the moment of sale, with each use case on the horizon where it acts.

```mermaid
flowchart TD
    N["Season ahead: network planning<br/>where to fly, when, with what aircraft"]:::biz --> R["Every day: revenue management<br/>seat inventory and price"]:::biz
    R --> S["At sale: direct, agency and NDC channels"]:::biz
    U5["UC5: Network and schedule planning simulation"]:::ai -.-> N
    U1["UC1: Demand forecasting for RM"]:::ai -.-> R
    U3["UC3: No-show and overbooking model"]:::ai -.-> R
    U2["UC2: Continuous and dynamic pricing"]:::ai -.-> R
    U4["UC4: Ancillary offer and bundle personalisation"]:::ai -.-> S
    U3 -->|"also feeds"| CAT["Catering meal counts"]:::biz
    IATA["IATA: a shift from static fare filings and booking classes<br/>toward offers and orders, continuous pricing<br/>and dynamic bundling (source)"]:::biz -.- S
    HC["Traffic rights and slot rules are hard constraints.<br/>No coordination signals with competitors."]:::rule -.- N
    S --> K["RASK, load factor, yield,<br/>ancillary revenue per passenger"]:::kpi
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC3 No-show and overbooking model

```mermaid
flowchart TD
    D["<b>Data</b><br/>• PNR attributes<br/>• Check-in status<br/>• Connection risk<br/>• Historical no-shows"]:::data --> M["<b>Technique</b><br/>Classification per passenger name record (PNR),<br/>rolled up to a flight-level no-show distribution"]:::ai
    M --> O["<b>Output</b><br/>Expected no-shows per flight"]:::ai
    O --> H["<b>Decision</b><br/>RM sets the overbooking level"]:::rule
    H --> K["<b>KPI that moves</b><br/>Spoilage, denied boarding cost, EU261 compensation"]:::kpi
    G["<b>Guard rail</b><br/>Avoid protected attributes and<br/>proxies such as nationality"]:::rule -.- H
    O --> CT["Same forecast feeds catering meal counts"]:::biz
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/05-uc1-demand-forecasting-for-revenue-management.md) · [UC2](../flows/use-cases/05-uc2-continuous-and-dynamic-pricing.md) · [UC3](../flows/use-cases/05-uc3-no-show-and-overbooking-model.md) · [UC4](../flows/use-cases/05-uc4-ancillary-offer-and-bundle-personalisation.md) · [UC5](../flows/use-cases/05-uc5-network-and-schedule-planning-simulation.md) · [interactive explorer](../flows/index.html#05-uc1)

### UC1. Demand forecasting for revenue management

- **Problem and KPI:** wrong seat protection for high-fare late bookers. Moves revenue per available seat km (RASK) and load factor.
- **Technique:** probabilistic time-series forecasting by origin-destination and point of sale, with unconstraining (estimating demand that was turned away).
- **Data:** bookings and cancellations, fares, competitor schedules and prices, events and holidays.
- **Build vs buy:** buy the RM system, build your own forecast features or overrides where the vendor allows it.
- **Risk and rules:** price competition law; no coordination signals with competitors.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Continuous and dynamic pricing

- **Problem and KPI:** a fixed ladder of 26 fare classes leaves money between steps. Moves yield and conversion.
- **Technique:** willingness-to-pay models plus price optimisation; reinforcement learning is still experimental here.
- **Data:** shopping requests (looks), bookings, competitor fares, customer context where consented.
- **Build vs buy:** buy the engine, own the willingness-to-pay data.
- **Risk and rules:** fairness and regulator attention to personalised pricing; GDPR profiling rules for EU customers. Keep price rules explainable.
- **Maturity / priority:** Emerging. Wave 2.

### UC3. No-show and overbooking model

- **Problem and KPI:** empty seats versus denied boarding. Moves spoilage, denied boarding cost and EU261 compensation.
- **Technique:** classification per passenger name record (PNR), rolled up to a flight-level no-show distribution.
- **Data:** PNR attributes, check-in status, connection risk, historical no-shows.
- **Build vs buy:** build. This was your skills-check model; it also feeds catering.
- **Risk and rules:** avoid protected attributes and proxies such as nationality.
- **Maturity / priority:** Proven. Wave 1.

### UC4. Ancillary offer and bundle personalisation

- **Problem and KPI:** same seat, bag and upgrade offer for everyone. Moves ancillary revenue per passenger and attach rate.
- **Technique:** propensity models and contextual bandits for which offer to show.
- **Data:** booking context, trip type, loyalty tier, past purchases.
- **Build vs buy:** build the models; buy the merchandising platform.
- **Risk and rules:** consent for personalisation, especially EU passengers.
- **Maturity / priority:** Proven. Wave 1.

### UC5. Network and schedule planning simulation

- **Problem and KPI:** picking new routes and frequencies on gut feel. Moves route profit and fleet use.
- **Technique:** market-size and passenger-choice (QSI or logit) models, then schedule optimisation and scenario simulation.
- **Data:** market demand data (MIDT or similar), competitor schedules, fleet, slots, traffic rights.
- **Build vs buy:** buy the planning suite, build your own scenarios.
- **Risk and rules:** traffic rights and slot rules are hard constraints.
- **Maturity / priority:** Proven. Wave 2.

## Interview angle

the CCO wants GenAI to “set prices”. Explain in plain words why an LLM is the wrong engine for price optimisation, and where GenAI does fit (explaining RM decisions to analysts, drafting route business cases).

---
[← Catering](04-catering.md) · [Index](../README.md) · [Cargo →](06-cargo.md)
