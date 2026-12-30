# 2. Ground services and airport

[← Airline operations](01-airline-operations.md) · [Index](../README.md) · [Engineering (MRO) →](03-engineering-mro.md)

Ground services turn the aircraft around: check-in, boarding, baggage, ramp handling, fuelling, cleaning, pushback, and transfer passengers at the hub. The turnaround is a tight sequence of tasks by different teams, so one late truck delays the whole flight.

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Turnaround monitoring with computer vision | Emerging | 2 |
| UC2 | Ground staff and equipment rostering | Proven | 1 |
| UC3 | Baggage mishandling prediction | Proven | 1 |
| UC4 | Passenger flow and queue forecasting | Proven | 2 |
| UC5 | Load control and weight-and-balance assistant | Experimental | 3 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC2, UC3 | UC4 | · |
| **Emerging** | · | UC1 | · |
| **Experimental** | · | · | UC5 |

## Where AI plugs into the workflow

*Why this visual:* Three parallel turnaround streams (passengers, bags, aircraft) that must meet at departure, because one late task delays the whole flight.

```mermaid
flowchart TD
    subgraph PAX["Passengers"]
      A1["Check-in"]:::biz --> A2["Transfer and security queues"]:::biz --> A3["Boarding"]:::biz
    end
    subgraph BAG["Baggage"]
      B1["Bag drop and sorting"]:::biz --> B2["Transfers to short connections"]:::biz --> B3["Loading"]:::biz
    end
    subgraph AC["Aircraft turnaround"]
      C1["Ramp handling, fuelling, cleaning"]:::biz --> C2["Load sheet"]:::biz --> C3["Pushback"]:::biz
    end
    A3 --> DEP["On-time departure"]:::kpi
    B3 --> DEP
    C3 --> DEP
    U2["UC2: Staff and equipment rostering"]:::ai -.-> A1
    U2 -.-> C1
    U4["UC4: Passenger flow and queue forecasting"]:::ai -.-> A2
    U3["UC3: Baggage mishandling prediction"]:::ai -.-> B2
    U1["UC1: Turnaround monitoring with computer vision"]:::ai -.-> C1
    U5["UC5: Load control assistant"]:::ai -.-> C2
    CERT["The certified load calculation decides;<br/>ML only suggests"]:::rule -.- C2
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC1 Turnaround monitoring with computer vision

```mermaid
flowchart TD
    D["<b>Data</b><br/>• Stand camera images<br/>• Planned turnaround schedule<br/>• Flight status"]:::data --> M["<b>Technique</b><br/>Computer vision detects events: doors open,<br/>fuel truck on stand, bags loading"]:::ai
    M --> O["<b>Output</b><br/>Which turnaround task is running late,<br/>before the door closes late"]:::ai
    O --> H["<b>Decision</b><br/>Ground team acts on the late task"]:::rule
    H --> K["<b>KPI that moves</b><br/>Turnaround time, on-time departure,<br/>ground safety events"]:::kpi
    G["<b>Guard rail</b><br/>Blur faces, state the purpose,<br/>never score individual staff"]:::rule -.- H
    S["Source: Schiphol Deep Turnaround uses two cameras<br/>per stand, snapshots every 5 seconds, one AI model"]:::biz -.- M
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/02-uc1-turnaround-monitoring-with-computer-vision.md) · [UC2](../flows/use-cases/02-uc2-ground-staff-and-equipment-rostering.md) · [UC3](../flows/use-cases/02-uc3-baggage-mishandling-prediction.md) · [UC4](../flows/use-cases/02-uc4-passenger-flow-and-queue-forecasting.md) · [UC5](../flows/use-cases/02-uc5-load-control-and-weight-and-balance-assistant.md) · [interactive explorer](../flows/index.html#02-uc1)

### UC1. Turnaround monitoring with computer vision

- **Problem and KPI:** nobody sees which turnaround task is late until the door closes late. Moves turnaround time, on-time departure, ground safety events.
- **Technique:** computer vision on apron cameras that detects events (doors open, fuel truck on stand, bags loading). Schiphol’s Deep Turnaround uses two cameras per stand, snapshots every 5 seconds and one AI model to spot events and predict turnaround delays ([Schiphol, source](https://schiphol.nl/en/aviation-solutions/deep-turnaround-how-does-it-work)).
- **Data:** stand camera images, planned turnaround schedule, flight status.
- **Build vs buy:** buy, usually with the airport. The airline consumes the event feed.
- **Risk and rules:** workers appear in images. Blur faces, state the purpose, and do not use it to score individual staff (that drifts toward EU AI Act worker monitoring).
- **Maturity / priority:** Emerging. Wave 2.

### UC2. Ground staff and equipment rostering

- **Problem and KPI:** too many or too few agents and vehicles per shift. Moves labour cost per turn and service level.
- **Technique:** demand forecasting by hour, then shift optimisation.
- **Data:** flight schedule, passenger loads, task standards per aircraft type, staff skills and contracts.
- **Build vs buy:** buy the workforce tool, build the demand forecast if the hub is complex.
- **Risk and rules:** labour law and fair allocation; keep humans approving rosters.
- **Maturity / priority:** Proven. Wave 1.

### UC3. Baggage mishandling prediction

- **Problem and KPI:** bags miss short connections. Moves mishandled bags per 1,000 passengers and claims cost.
- **Technique:** classification on transfer time, terminal distance and belt load, then a rule to fast-track risky bags.
- **Data:** bag source messages, scan events, connection times, sorting system logs.
- **Build vs buy:** build. It is cheap and uses data you already hold.
- **Risk and rules:** low. Bag tags carry passenger names, so apply data minimisation.
- **Maturity / priority:** Proven. Wave 1.

### UC4. Passenger flow and queue forecasting

- **Problem and KPI:** check-in and transfer security queues. Moves wait time and counter staffing.
- **Technique:** time-series forecasting by 15-minute slot.
- **Data:** bookings, check-in channel mix, historical show-up times, sensor counts.
- **Build vs buy:** often shared with the airport operator.
- **Risk and rules:** if cameras count people, avoid identification; aggregate counts only.
- **Maturity / priority:** Proven. Wave 2.

### UC5. Load control and weight-and-balance assistant

- **Problem and KPI:** last-minute load sheet changes. Moves departure punctuality and fuel.
- **Technique:** prediction of final baggage and cargo weight, inside the certified load control system.
- **Data:** bookings, bag counts, cargo manifests, historical weights.
- **Build vs buy:** buy. Load control is a regulated, certified process.
- **Risk and rules:** safety critical. ML only suggests; the certified calculation decides.
- **Maturity / priority:** Experimental. Wave 3.

## Interview angle

the camera model detects fuel-truck arrival at 92% recall. Three months later accuracy drops on two stands. Name what drifted (lighting, new truck livery, camera angle) and how your monitoring would have caught it before ops noticed.

---
[← Airline operations](01-airline-operations.md) · [Index](../README.md) · [Engineering (MRO) →](03-engineering-mro.md)
