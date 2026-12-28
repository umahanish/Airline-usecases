# 15. How use cases connect across lines

[← Shared data and AI platform](14-shared-data-and-ai-platform.md) · [Index](../README.md) · [Value vs feasibility →](16-value-vs-feasibility.md)

One disruption event touches seven lines within minutes, so the biggest value comes from wiring the use cases together, not from any one model. The drawing below shows the disruption chain; the list after it shows four more chains.

![One disruption event drives six lines of response](../assets/disruption-chain.svg)

The same chain in time order. Operations publishes the event once; each line runs its own model or optimiser on it and approves its own change.

```mermaid
sequenceDiagram
    participant OPS as Operations
    participant EV as Event, published once
    participant CR as Crew
    participant GR as Ground
    participant CA as Catering
    participant CG as Cargo
    participant SU as Support
    participant LO as Loyalty
    OPS->>OPS: Delay model predicts the disruption
    OPS->>EV: Publish "flight delayed or cancelled"
    par Each line subscribes
        EV->>CR: Crew recovery optimiser swaps in legal crew
    and
        EV->>GR: Re-plan gates and stands, fast-track bags
    and
        EV->>CA: Re-forecast meal counts
    and
        EV->>CG: Re-plan belly space and offloads
    and
        EV->>SU: Send rebooking options before the gate
    and
        EV->>LO: Pick a recovery gesture
    end
    Note over CR,LO: Each line's system of record approves its own change
```

## Other chains worth designing end to end

### No-show forecast chain

```mermaid
flowchart TD
    S0["Commercial no-show model"]:::ai
    S1["Overbooking (commercial)"]:::ai
    S2["Meal counts (catering)"]:::ai
    S3["Belly cargo space (cargo)"]:::ai
    S4["Standby passengers at the gate (ground)"]:::ai
    S0 --> S1 --> S2 --> S3 --> S4
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

### Aircraft health chain

```mermaid
flowchart TD
    S0["Predictive maintenance alert (engineering)"]:::ai
    S1["Spare part pre-positioned (engineering)"]:::ai
    S2["Aircraft swap planned (operations)"]:::ai
    S3["Crew and catering follow the new aircraft type"]:::ai
    S4["Customers told only if the schedule changes"]:::ai
    S0 --> S1 --> S2 --> S3 --> S4
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

### Customer value chain

```mermaid
flowchart TD
    S0["Customer 360 (data)"]:::ai
    S1["Member value and churn risk (loyalty)"]:::ai
    S2["Offer ranking (digital)"]:::ai
    S3["Service recovery after disruption (loyalty and support)"]:::ai
    S4["Voice of customer feedback"]:::ai
    S0 --> S1 --> S2 --> S3 --> S4
    S4 -.->|"loops back"| S0
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

### Money chain

```mermaid
flowchart TD
    S0["Booking and payment fraud (finance)"]:::ai
    S1["Revenue accounting checks (finance)"]:::ai
    S2["Supplier invoice checks against flown movements (finance and ops)"]:::ai
    S3["Contract obligations (corporate)"]:::ai
    S0 --> S1 --> S2 --> S3
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## Design rule

connect lines through events and data products (“flight AB123 cancelled” published once), not point-to-point integrations. Each line then subscribes and runs its own model or agent. An orchestrating agent can propose the joined-up plan, but each line’s system of record still approves its own change.

```mermaid
flowchart TD
    subgraph AVOID["Avoid: point-to-point integrations"]
      a1["Ops"]:::biz --- a2["Crew"]:::biz
      a1 --- a3["Catering"]:::biz
      a2 --- a3
      a3 --- a4["Support"]:::biz
      a1 --- a4
    end
    subgraph PREFER["Prefer: events and data products"]
      e0["flight AB123 cancelled,<br/>published once"]:::data --> b1["Crew"]:::ai
      e0 --> b2["Catering"]:::ai
      e0 --> b3["Support"]:::ai
      OA["Orchestrating agent proposes<br/>the joined-up plan"]:::ai -.-> e0
      b1 --> SR["Each line's system of record<br/>approves its own change"]:::rule
      b2 --> SR
      b3 --> SR
    end
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

---
[← Shared data and AI platform](14-shared-data-and-ai-platform.md) · [Index](../README.md) · [Value vs feasibility →](16-value-vs-feasibility.md)
