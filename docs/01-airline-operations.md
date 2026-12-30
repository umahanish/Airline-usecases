# 1. Airline operations

[Index](../README.md) · [Ground services →](02-ground-services.md)

The operations control centre (OCC) runs the day: flight planning and dispatch, tracking every aircraft, and recovering the schedule when weather, air traffic or a technical fault breaks it. Most cost and most customer pain start here, so ops data feeds almost every other line.

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Delay and disruption prediction | Proven | 1 |
| UC2 | Disruption recovery optimisation | Emerging | 2 |
| UC3 | Flight route and fuel optimisation | Proven | 1 |
| UC4 | Fuel uplift (how much fuel to load) prediction | Proven | 1 |
| UC5 | OCC copilot (GenAI) | Emerging | 2 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1, UC3, UC4 | · | · |
| **Emerging** | · | UC2, UC5 | · |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* Control-centre workflow (plan, track, recover) with the five use cases plugged in, plus a data-to-decision flow for delay prediction.

```mermaid
flowchart TD
    subgraph PLAN["1. Plan and dispatch"]
      P1["Flight planning and dispatch"]:::biz
    end
    subgraph TRACK["2. Track every aircraft"]
      T1["Live flight status, weather,<br/>air traffic and slot restrictions"]:::biz
    end
    subgraph RECOVER["3. Recover the schedule"]
      R1["Re-plan aircraft, crew<br/>and passengers"]:::biz
    end
    P1 --> T1 --> R1
    U3["UC3: Flight route and fuel optimisation"]:::ai -.-> P1
    U4["UC4: Fuel uplift prediction"]:::ai -.-> P1
    U1["UC1: Delay and disruption prediction"]:::ai -.-> T1
    U5["UC5: OCC copilot, read-only"]:::ai -.-> T1
    U2["UC2: Disruption recovery optimisation"]:::ai -.-> R1
    HR["Dispatcher and captain stay in the loop.<br/>Captain discretion and minimum fuel rules win.<br/>Crew legality is a hard constraint."]:::rule -.- R1
    R1 --> X["Ops data feeds almost<br/>every other line"]:::kpi
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC1 Delay and disruption prediction

```mermaid
flowchart TD
    D["<b>Data</b><br/>• Flight schedule and movement messages<br/>• Weather, slot and ATC flow restrictions<br/>• Turnaround events<br/>• Historical delays"]:::data --> M["<b>Technique</b><br/>Gradient-boosted trees on flight-leg features,<br/>plus graph features for aircraft and crew rotations"]:::ai
    M --> O["<b>Output</b><br/>Knock-on delay risk per flight,<br/>with the top drivers shown"]:::ai
    O --> H["<b>Decision</b><br/>Controller decides what to do"]:::rule
    H --> K["<b>KPI that moves</b><br/>On-time performance, delay minutes, misconnects"]:::kpi
    G["<b>Guard rail</b><br/>Controllers ignore an unexplained score,<br/>so always show the drivers"]:::rule -.- H
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/01-uc1-delay-and-disruption-prediction.md) · [UC2](../flows/use-cases/01-uc2-disruption-recovery-optimisation.md) · [UC3](../flows/use-cases/01-uc3-flight-route-and-fuel-optimisation.md) · [UC4](../flows/use-cases/01-uc4-fuel-uplift-prediction.md) · [UC5](../flows/use-cases/01-uc5-occ-copilot-genai.md) · [interactive explorer](../flows/index.html#01-uc1)

### UC1. Delay and disruption prediction

- **Problem and KPI:** late detection of knock-on delays. Moves on-time performance (OTP), delay minutes, misconnects.
- **Technique:** gradient-boosted trees on flight-leg features, plus graph features for aircraft and crew rotations.
- **Data:** flight schedule, movement messages, weather, slot and ATC flow restrictions, turnaround events, historical delays.
- **Build vs buy:** build. The rotation network is your own edge; buy the weather and flow feeds.
- **Risk and rules:** low regulatory risk. Main risk is controllers ignoring an unexplained score, so show the top drivers.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Disruption recovery optimisation

- **Problem and KPI:** slow manual re-planning of aircraft, crew and passengers. Moves recovery time, cancellations, passenger compensation cost.
- **Technique:** mixed-integer optimisation, with ML to shrink the search space. A study on a US airline with more than 2,800 daily flights combined the two for crew recovery and beat benchmark methods ([Transportation Science paper, source](https://trid.trb.org/View/2686231)).
- **Data:** live schedule, aircraft status, crew legality, passenger itineraries, airport curfews and slots.
- **Build vs buy:** usually buy the solver platform, build the cost model and the scenarios.
- **Risk and rules:** crew legality and rest rules are hard constraints, never soft penalties.
- **Maturity / priority:** Emerging. Wave 2.

### UC3. Flight route and fuel optimisation

- **Problem and KPI:** fuel burn and flight time. Moves fuel per block hour and CO2.
- **Technique:** optimisation over weather, winds and traffic, with ML forecasts of congestion. Alaska Airlines reports Air Space Intelligence’s Flyways found optimisation chances on 55% of flights and 3 to 5% fuel savings on flights over four hours ([Alaska Airlines news, Aug 2024, source](https://news.alaskaair.com/operations/how-ai-is-helping-alaska-airlines-plan-better-flight-routes-and-lower-emissions/)).
- **Data:** flight plans, weather and wind grids, airspace restrictions, traffic flow.
- **Build vs buy:** buy. Specialist vendors and flight-planning systems own this.
- **Risk and rules:** the dispatcher and captain stay in the loop. Outputs must be ATC compliant. EASA Level 1 style assistance.
- **Maturity / priority:** Proven. Wave 1.

### UC4. Fuel uplift (how much fuel to load) prediction

- **Problem and KPI:** extra fuel carried “just in case” burns fuel itself. Moves discretionary fuel and cost.
- **Technique:** quantile regression on actual burn and holding history, so planners see a safe upper range, not one number.
- **Data:** flight plans, actual burn from aircraft data, holding and diversion history, weather.
- **Build vs buy:** build or buy; many fuel-efficiency vendors offer it.
- **Risk and rules:** safety. Captain discretion and minimum fuel rules always win. Recommendation only.
- **Maturity / priority:** Proven. Wave 1.

### UC5. OCC copilot (GenAI)

- **Problem and KPI:** controllers search manuals, NOTAMs and past events by hand. Moves time to decision.
- **Technique:** RAG over operations manuals, NOTAMs and past disruption logs, with tool calls that read live status. Read-only.
- **Data:** operations manual, NOTAMs, event logs, live flight status.
- **Build vs buy:** build on your LLM gateway; content is airline specific.
- **Risk and rules:** hallucination in a safety setting. Cite every answer to its source; no write actions.
- **Maturity / priority:** Emerging. Wave 2.

## Interview angle

your delay model scores 0.85 AUC. The COO asks what that is worth. Walk from precision at the alert threshold to delay minutes avoided, then to money per minute (illustrative), and say what you would measure after go-live to prove it.

---
[Index](../README.md) · [Ground services →](02-ground-services.md)
