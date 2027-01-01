# 4. Catering services

[← Engineering (MRO)](03-engineering-mro.md) · [Index](../README.md) · [Commercial →](05-commercial.md)

Catering plans menus, orders food, produces meals in the flight kitchen, and loads trolleys by flight and cabin. Meal counts are fixed days ahead but passenger numbers keep changing, so waste and shortages both cost money.

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Meal quantity forecasting | Proven | 1 |
| UC2 | Meal choice prediction | Emerging | 2 |
| UC3 | Pre-order and personalised menu | Emerging | 2 |
| UC4 | Kitchen production and procurement planning | Proven | 2 |
| UC5 | Waste measurement with computer vision | Emerging | 3 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1 | UC4 | · |
| **Emerging** | · | UC2, UC3 | UC5 |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* A forecast-to-trolley loop, where waste measured after the flight becomes the label that trains the next forecast.

```mermaid
flowchart TD
    BK["Bookings by cabin keep changing"]:::data --> U1["UC1: Meal quantity forecast,<br/>updated as departure nears"]:::ai
    U2["UC2: Meal choice prediction"]:::ai --> MP["Meal plan by flight and cabin"]:::biz
    U1 --> MP
    U3["UC3: Pre-order and personalised menu"]:::ai --> MP
    SM["Special meals (allergy, religious):<br/>rule-based, never cut by the model"]:::rule --> MP
    MP --> U4["UC4: Kitchen production<br/>and procurement planning"]:::ai
    U4 --> L["Trolleys loaded by flight and cabin"]:::biz
    L --> FL["Flight"]:::biz
    FL --> U5["UC5: Waste measurement with<br/>computer vision on returned trolleys"]:::ai
    U5 -->|"label for UC1 and UC2"| U1
    U5 -->|"label"| U2
    FL --> K["Less food waste, fewer<br/>no-choice-left complaints"]:::kpi
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC1 Meal quantity forecasting

```mermaid
flowchart TD
    D["<b>Data</b><br/>• Bookings by cabin<br/>• No-show history<br/>• Check-in counts<br/>• Special meal requests"]:::data --> M["<b>Technique</b><br/>Passenger-count forecast by cabin,<br/>reusing the commercial no-show model"]:::ai
    M --> O["<b>Output</b><br/>Meals to load per cabin"]:::ai
    O --> H["<b>Decision</b><br/>Catering sets the meal counts"]:::rule
    H --> K["<b>KPI that moves</b><br/>Food waste, cost per passenger,<br/>no-choice-left complaints"]:::kpi
    G["<b>Guard rail</b><br/>Special meals are rule-based<br/>and never cut by the model"]:::rule -.- H
    S["Source: KLM TRAYS forecasts from 17 days out to 20 minutes<br/>before departure; KLM reports a 63% cut in food waste<br/>in a three-month analysis"]:::biz -.- M
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/04-uc1-meal-quantity-forecasting.md) · [UC2](../flows/use-cases/04-uc2-meal-choice-prediction.md) · [UC3](../flows/use-cases/04-uc3-pre-order-and-personalised-menu.md) · [UC4](../flows/use-cases/04-uc4-kitchen-production-and-procurement-planning.md) · [UC5](../flows/use-cases/04-uc5-waste-measurement-with-computer-vision.md) · [interactive explorer](../flows/index.html#04-uc1)

### UC1. Meal quantity forecasting

- **Problem and KPI:** meals loaded for passengers who never show. Moves food waste, cost per passenger, “no choice left” complaints.
- **Technique:** passenger-count forecasting by cabin, updated as departure nears. KLM’s TRAYS model forecasts from 17 days out to 20 minutes before departure; KLM reports a 63% cut in food waste in a three-month analysis versus catering every booked passenger ([SkyTeam on KLM, source](https://intouch.skyteam.com/articles/klm-deploys-artificial-intelligence-to-combat-food-waste/)).
- **Data:** bookings by cabin, no-show history, check-in counts, special meal requests.
- **Build vs buy:** build. It reuses the commercial no-show model.
- **Risk and rules:** special meals (allergy, religious) must never be cut by the model; they are rule-based.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Meal choice prediction

- **Problem and KPI:** the second main course runs out in row 30. Moves choice availability and waste per dish.
- **Technique:** demand share by route, time of day and passenger mix.
- **Data:** past onboard consumption and leftover counts, menu cycles, passenger nationality mix (aggregate).
- **Build vs buy:** build, or with the caterer.
- **Risk and rules:** avoid using sensitive traits per person; use route-level aggregates.
- **Maturity / priority:** Emerging. Wave 2.

### UC3. Pre-order and personalised menu

- **Problem and KPI:** guessing what premium passengers want. Moves satisfaction and ancillary revenue.
- **Technique:** recommender on past choices plus digital pre-order.
- **Data:** pre-order history, loyalty profile, menu catalogue.
- **Build vs buy:** build inside the digital channel.
- **Risk and rules:** dietary choices can reveal religion or health, which is sensitive data under PDPPL and GDPR. Consent, minimal retention, and a permit from the regulator under PDPPL Art. 16.
- **Maturity / priority:** Emerging. Wave 2.

### UC4. Kitchen production and procurement planning

- **Problem and KPI:** ingredient over-ordering and spoilage. Moves cost of goods and waste.
- **Technique:** forecast-driven purchase optimisation.
- **Data:** meal forecasts, recipes, supplier lead times, shelf life.
- **Build vs buy:** buy or extend the caterer’s ERP.
- **Risk and rules:** food safety traceability must stay intact.
- **Maturity / priority:** Proven. Wave 2.

### UC5. Waste measurement with computer vision

- **Problem and KPI:** no reliable data on what comes back uneaten. Moves forecast accuracy (it is the label for use cases 1 and 2).
- **Technique:** images of returned trolleys classified by dish and fill level.
- **Data:** images at the unloading line.
- **Build vs buy:** buy.
- **Risk and rules:** low. Keep staff out of frame.
- **Maturity / priority:** Emerging. Wave 3.

## Interview angle

finance says the meal model cut waste but cabin crew report more shortages. Explain why one accuracy number hides this, and how you would set an asymmetric target (shortage costs more than waste) and report both.

---
[← Engineering (MRO)](03-engineering-mro.md) · [Index](../README.md) · [Commercial →](05-commercial.md)
