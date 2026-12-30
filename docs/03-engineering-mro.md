# 3. Technical and engineering (MRO)

[← Ground services](02-ground-services.md) · [Index](../README.md) · [Catering →](04-catering.md)

Engineering keeps the fleet airworthy: line maintenance between flights, base checks in the hangar, engine and component shops, spare parts, and technical records. An aircraft on ground (AOG) for a fault is one of the most expensive events an airline has.

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Predictive maintenance on aircraft systems | Proven | 1 |
| UC2 | Spare parts demand forecasting | Proven | 2 |
| UC3 | Technical log and defect text mining | Emerging | 1 |
| UC4 | Engineer troubleshooting assistant (GenAI) | Emerging | 2 |
| UC5 | Visual inspection (drones and borescope images) | Experimental | 3 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1 | UC2 | · |
| **Emerging** | UC3 | UC4 | · |
| **Experimental** | · | · | UC5 |

## Where AI plugs into the workflow

*Why this visual:* A maintenance loop: sensor data to alert, inspection, part and fix, then the technical log feeds the next model.

```mermaid
flowchart TD
    S["Aircraft flies: condition monitoring,<br/>flight data and fault messages"]:::data --> U1["UC1: Predictive maintenance alert"]:::ai
    U1 --> I["Inspection triggered"]:::biz
    U1 --> U2["UC2: Spare parts demand forecast"]:::ai
    U2 --> P["Part in stock when needed"]:::biz
    U5["UC5: Visual inspection, drones and borescope"]:::ai -.-> I
    I --> FIX["Line or base maintenance fix"]:::biz
    P --> FIX
    U4["UC4: Engineer troubleshooting assistant,<br/>cites the exact manual task"]:::ai -.-> FIX
    FIX --> TL["Technical log and work orders"]:::data
    TL --> U3["UC3: Defect text mining,<br/>repeat patterns by ATA chapter"]:::ai
    TL -->|"removal history"| U1
    AW["Airworthiness: never skip a required task.<br/>Approved maintenance programme and the authority rule.<br/>Human sign-off stays."]:::rule -.- I
    FIX --> K["Fewer technical delays and AOG hours"]:::kpi
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC1 Predictive maintenance on aircraft systems

```mermaid
flowchart TD
    D["<b>Data</b><br/>• Aircraft condition monitoring and flight data<br/>• Fault messages<br/>• Maintenance logs<br/>• Component removal history"]:::data --> M["<b>Technique</b><br/>Anomaly detection and failure prediction<br/>on sensor time series"]:::ai
    M --> O["<b>Output</b><br/>Component failure risk"]:::ai
    O --> H["<b>Decision</b><br/>Engineering triggers an inspection"]:::rule
    H --> K["<b>KPI that moves</b><br/>Technical delays, AOG hours, dispatch reliability"]:::kpi
    G["<b>Guard rail</b><br/>A prediction triggers an inspection;<br/>it never skips a required task"]:::rule -.- H
    BB["Buy the manufacturer platform for broad coverage,<br/>build models for your own high-cost failure modes"]:::biz -.- M
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/03-uc1-predictive-maintenance-on-aircraft-systems.md) · [UC2](../flows/use-cases/03-uc2-spare-parts-demand-forecasting.md) · [UC3](../flows/use-cases/03-uc3-technical-log-and-defect-text-mining.md) · [UC4](../flows/use-cases/03-uc4-engineer-troubleshooting-assistant-genai.md) · [UC5](../flows/use-cases/03-uc5-visual-inspection-drones-and-borescope-images.md) · [interactive explorer](../flows/index.html#03-uc1)

### UC1. Predictive maintenance on aircraft systems

- **Problem and KPI:** unscheduled removals and AOG. Moves technical delays, AOG hours, dispatch reliability.
- **Technique:** anomaly detection and failure prediction on sensor time series. Airbus says Skywise Predictive Maintenance+ has more than 200 algorithms across hundreds of parts, aiming at fewer technical delays and AOG events ([Airbus on Vueling, June 2023, source](https://www.aircraft.airbus.com/en/newsroom/press-releases/2023-06-vueling-chooses-skywise-predictive-maintenance-powered-by-the)).
- **Data:** aircraft condition monitoring and flight data, fault messages, maintenance logs, component removal history.
- **Build vs buy:** buy the manufacturer platform for broad coverage, build models for your own high-cost failure modes.
- **Risk and rules:** airworthiness. Predictions trigger an inspection, never skip a required task. Approved maintenance programme and the authority still rule.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Spare parts demand forecasting

- **Problem and KPI:** too much stock or a missing part. Moves inventory value, AOG from parts, fill rate.
- **Technique:** intermittent-demand forecasting (Croston-style or ML), linked to the predictive maintenance alerts.
- **Data:** part consumption, removal forecasts, lead times, pooling contracts.
- **Build vs buy:** build on top of the ERP; the forecast logic is yours.
- **Risk and rules:** low. Watch rare-part bias.
- **Maturity / priority:** Proven. Wave 2.

### UC3. Technical log and defect text mining

- **Problem and KPI:** repeat defects hidden in free text. Moves repeat-defect rate and troubleshooting time.
- **Technique:** NLP classification and clustering of pilot and engineer write-ups to ATA chapters, then an LLM summary of repeat patterns.
- **Data:** technical log entries, work orders, deferred defects.
- **Build vs buy:** build; text is airline specific.
- **Risk and rules:** the record of truth stays the approved technical record. LLM output is advisory.
- **Maturity / priority:** Emerging. Wave 1.

### UC4. Engineer troubleshooting assistant (GenAI)

- **Problem and KPI:** time spent searching manuals at night on the ramp. Moves fault-isolation time.
- **Technique:** RAG over the aircraft maintenance manual, fault isolation manual and past fixes, with citations to the exact task.
- **Data:** manufacturer manuals (licence terms apply), past work orders.
- **Build vs buy:** increasingly offered by manufacturers; build only on content you may use.
- **Risk and rules:** the engineer must follow the approved manual task, not the chatbot’s wording. Revision control matters.
- **Maturity / priority:** Emerging. Wave 2.

### UC5. Visual inspection (drones and borescope images)

- **Problem and KPI:** slow, variable damage inspection. Moves inspection time and finding rate.
- **Technique:** computer vision for dents, lightning strikes, blade damage.
- **Data:** drone and borescope imagery, labelled damage records.
- **Build vs buy:** buy; needs approval for use in a maintenance process.
- **Risk and rules:** certification is the long pole. Human sign-off stays.
- **Maturity / priority:** Experimental. Wave 3.

## Interview angle

a model flags a bleed valve at 70% failure risk within 10 flights. The engineering director asks whether to pull it now. Compare the cost of a false alarm (part plus labour) with the cost of a missed failure (AOG, delay, passengers) and show the threshold that minimises expected cost. All figures illustrative.

---
[← Ground services](02-ground-services.md) · [Index](../README.md) · [Catering →](04-catering.md)
