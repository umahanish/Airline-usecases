# 9. Crew management

[← Customer support](08-customer-support.md) · [Index](../README.md) · [Corporate →](10-corporate.md)

Crew management builds pairings (sequences of flights a crew flies from base and back), rosters them to named pilots and cabin crew, tracks training and licences, and re-plans on the day when crew run out of legal duty time. Flight time limitations are law, so every model sits inside hard rules.

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Pairing and rostering optimisation | Proven | 1 |
| UC2 | Crew recovery on the day of operations | Emerging | 2 |
| UC3 | Standby and reserve crew sizing | Proven | 1 |
| UC4 | Fatigue risk modelling | Proven | 2 |
| UC5 | Crew self-service assistant (GenAI) | Emerging | 2 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1, UC3 | UC4 | · |
| **Emerging** | · | UC2, UC5 | · |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* The crew planning horizon from pairings to the day of operations, drawn inside a box of hard rules because flight time limitations are law.

```mermaid
flowchart TD
    subgraph LAW["Hard rules around everything: flight time limitations, fatigue rules, union agreements"]
      PA["Build pairings: flights from<br/>base and back"]:::biz --> RO["Roster to named pilots and cabin crew"]:::biz
      RO --> SB["Size the standby and reserve pool"]:::biz
      SB --> DO["Day of operations:<br/>re-plan when duty time runs out"]:::biz
    end
    U1["UC1: Pairing and rostering optimisation"]:::ai -.-> PA
    U1 -.-> RO
    U4["UC4: Fatigue risk modelling, scores pairings"]:::ai -.-> PA
    U3["UC3: Standby and reserve crew sizing"]:::ai -.-> SB
    U2["UC2: Crew recovery on the day"]:::ai -.-> DO
    U5["UC5: Crew self-service assistant,<br/>informational; swaps go to the rules engine"]:::ai -.-> RO
    DO --> K["Fewer crew-caused cancellations"]:::kpi
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC2 Crew recovery on the day of operations

```mermaid
flowchart TD
    D["<b>Data</b><br/>• Live crew legality and positions<br/>• Delays (from the operations delay model)<br/>• Standby pool"]:::data --> M["<b>Technique</b><br/>Optimisation, with ML to prune the options"]:::ai
    M --> O["<b>Output</b><br/>Legal crew and standby swaps"]:::ai
    O --> H["<b>Decision</b><br/>Human controller approves"]:::rule
    H --> K["<b>KPI that moves</b><br/>Crew-caused cancellations and recovery time"]:::kpi
    G["<b>Guard rail</b><br/>Never break legality"]:::rule -.- H
    S["Source: a study on a US airline with more than 2,800<br/>daily flights combined optimisation and ML for crew recovery"]:::biz -.- M
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/09-uc1-pairing-and-rostering-optimisation.md) · [UC2](../flows/use-cases/09-uc2-crew-recovery-on-the-day-of-operations.md) · [UC3](../flows/use-cases/09-uc3-standby-and-reserve-crew-sizing.md) · [UC4](../flows/use-cases/09-uc4-fatigue-risk-modelling.md) · [UC5](../flows/use-cases/09-uc5-crew-self-service-assistant-genai.md) · [interactive explorer](../flows/index.html#09-uc1)

### UC1. Pairing and rostering optimisation

- **Problem and KPI:** crew cost and productivity. Moves block hours per crew member, hotel nights, deadheads.
- **Technique:** large-scale optimisation (column generation, integer programming). This is operations research, not deep learning.
- **Data:** schedule, crew contracts and rules, bases, qualifications, bids and preferences.
- **Build vs buy:** buy. Mature specialist vendors; you configure rules and costs.
- **Risk and rules:** flight time limitations and fatigue rules; union agreements.
- **Maturity / priority:** Proven. Wave 1 (already exists at most airlines; the AI work is around it).

### UC2. Crew recovery on the day of operations

- **Problem and KPI:** crew run out of duty time during a disruption. Moves cancellations caused by crew and recovery time.
- **Technique:** optimisation with ML to prune options, as in the US study on more than 2,800 daily flights ([Transportation Science, source](https://trid.trb.org/View/2686231)).
- **Data:** live crew legality, positions, delays, standby pool.
- **Build vs buy:** buy the solver, build the delay-prediction input.
- **Risk and rules:** never break legality; human controller approves.
- **Maturity / priority:** Emerging. Wave 2.

### UC3. Standby and reserve crew sizing

- **Problem and KPI:** too many paid standbys or too few on a bad day. Moves reserve cost and crew-caused cancellations.
- **Technique:** probabilistic forecast of sickness and disruption by base and day.
- **Data:** sickness history, disruption history, season, schedule.
- **Build vs buy:** build.
- **Risk and rules:** sickness data is health data under PDPPL and GDPR; aggregate, never per person.
- **Maturity / priority:** Proven. Wave 1.

### UC4. Fatigue risk modelling

- **Problem and KPI:** fatigue is a safety risk. Moves fatigue reports on high-risk pairings.
- **Technique:** bio-mathematical fatigue models scoring pairings, inside the fatigue risk management system.
- **Data:** pairings, time zones, duty times, crew fatigue reports.
- **Build vs buy:** buy validated models.
- **Risk and rules:** safety management system and authority oversight.
- **Maturity / priority:** Proven. Wave 2.

### UC5. Crew self-service assistant (GenAI)

- **Problem and KPI:** crew call scheduling with rule questions. Moves crew-desk contact volume.
- **Technique:** RAG over the crew agreement and operations manual, plus read-only roster lookups; swap requests go to the rules engine.
- **Data:** crew agreements, manuals, the crew member’s own roster.
- **Build vs buy:** build.
- **Risk and rules:** worker task allocation and monitoring are EU AI Act high-risk uses where EU law applies; keep the assistant informational.
- **Maturity / priority:** Emerging. Wave 2.

## Interview angle

a vendor pitches “AI rostering”. Ask what is actually optimisation, what is ML, and what is a chatbot on top. Then explain to HR why an AI that allocates tasks to named crew can be high-risk under the EU AI Act.

---
[← Customer support](08-customer-support.md) · [Index](../README.md) · [Corporate →](10-corporate.md)
