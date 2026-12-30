# 12. Loyalty

[← Digital and e-commerce](11-digital-and-e-commerce.md) · [Index](../README.md) · [Data and analytics office →](13-data-and-analytics-office.md)

The loyalty programme enrols members, earns and burns miles or points, manages tiers, and sells miles to partners such as banks and hotels. It often runs as a separate business with its own profit, and miles not yet used are a liability on the balance sheet.

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Member churn and tier-drop prediction | Proven | 1 |
| UC2 | Next best offer for earn and burn | Proven | 2 |
| UC3 | Breakage and liability forecasting | Proven | 2 |
| UC4 | Loyalty fraud and account takeover | Proven | 1 |
| UC5 | Service recovery after disruption | Emerging | 1 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1, UC4 | UC2, UC3 | · |
| **Emerging** | UC5 | · | · |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* The member lifecycle loop (enrol, earn, burn, tier), with partner revenue coming in and unused miles sitting as a liability.

```mermaid
flowchart TD
    EN["Enrol"]:::biz --> EA["Earn miles"]:::biz --> BU["Burn miles"]:::biz --> TI["Tier status"]:::biz --> EA
    PT["Partners such as banks and hotels buy miles"]:::biz --> EA
    EA --> LI["Unused miles: a liability<br/>on the balance sheet"]:::data
    U2["UC2: Next best offer for earn and burn"]:::ai -.-> EA
    U2 -.-> BU
    U4["UC4: Loyalty fraud and account takeover"]:::ai -.-> BU
    U1["UC1: Churn and tier-drop prediction"]:::ai -.-> TI
    U3["UC3: Breakage and liability forecasting"]:::ai -.-> LI
    DIS["Disruption event from operations"]:::data --> U5["UC5: Service recovery after disruption"]:::ai --> TI
    K["Top-tier retention and revenue per member"]:::kpi
    TI --> K
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC1 Member churn with uplift modelling

```mermaid
flowchart TD
    D["<b>Data</b><br/>• Flight and spend history<br/>• Tier status<br/>• Complaints and disruptions suffered<br/>• Partner activity"]:::data --> M["<b>Technique</b><br/>Survival or classification model for churn risk,<br/>then uplift modelling"]:::ai
    M --> O["<b>Output</b><br/>Members a retention offer actually changes"]:::ai
    O --> H["<b>Decision</b><br/>Marketing sends the offer only to them"]:::rule
    H --> K["<b>KPI that moves</b><br/>Retention of top tiers, revenue per member"]:::kpi
    G["<b>Guard rail</b><br/>Marketing consent; GDPR profiling"]:::rule -.- H
    BR["Why: a 90% accurate churn model can be useless<br/>at a low base rate; uplift is the number that pays"]:::biz -.- O
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/12-uc1-member-churn-and-tier-drop-prediction.md) · [UC2](../flows/use-cases/12-uc2-next-best-offer-for-earn-and-burn.md) · [UC3](../flows/use-cases/12-uc3-breakage-and-liability-forecasting.md) · [UC4](../flows/use-cases/12-uc4-loyalty-fraud-and-account-takeover.md) · [UC5](../flows/use-cases/12-uc5-service-recovery-after-disruption.md) · [interactive explorer](../flows/index.html#12-uc1)

### UC1. Member churn and tier-drop prediction

- **Problem and KPI:** frequent flyers quietly move to a rival. Moves retention of top tiers and revenue per member.
- **Technique:** survival or classification models, then uplift modelling to pick who a retention offer actually changes.
- **Data:** flight and spend history, tier status, complaints and disruptions suffered, partner activity.
- **Build vs buy:** build.
- **Risk and rules:** consent for marketing use; GDPR profiling.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Next best offer for earn and burn

- **Problem and KPI:** members sit on miles or get irrelevant offers. Moves redemption rate, partner revenue, email unsubscribe rate.
- **Technique:** recommender plus contextual bandits across channels.
- **Data:** member profile, redemption catalogue, partner offers.
- **Build vs buy:** build models, buy the campaign tool.
- **Risk and rules:** marketing consent; frequency caps.
- **Maturity / priority:** Proven. Wave 2.

### UC3. Breakage and liability forecasting

- **Problem and KPI:** how many miles will never be used. Moves accuracy of the deferred revenue liability.
- **Technique:** cohort survival models of points expiry and redemption.
- **Data:** accrual and redemption ledgers, expiry rules.
- **Build vs buy:** build with finance; auditors review the method.
- **Risk and rules:** accounting standard (IFRS 15) and audit; explainability matters more than accuracy points.
- **Maturity / priority:** Proven. Wave 2.

### UC4. Loyalty fraud and account takeover

- **Problem and KPI:** stolen miles redeemed for tickets. Moves fraud losses and member trust.
- **Technique:** anomaly detection on logins and redemptions, graph links between accounts.
- **Data:** login events, redemptions, device signals.
- **Build vs buy:** buy or reuse the payment fraud stack.
- **Risk and rules:** security; automated blocks need a fast appeal route.
- **Maturity / priority:** Proven. Wave 1.

### UC5. Service recovery after disruption

- **Problem and KPI:** a gold member stranded twice in a month gets nothing. Moves member NPS and retention after disruption.
- **Technique:** rules plus a churn-risk score decide the gesture (miles, lounge, upgrade); GenAI writes the personal message.
- **Data:** disruption events from operations, member value and history.
- **Build vs buy:** build; this is a cross-line flow ([section 15](15-cross-line-chains.md)).
- **Risk and rules:** consistent treatment; avoid unfair differences by protected traits.
- **Maturity / priority:** Emerging. Wave 1.

## Interview angle

marketing says the churn model is 90% accurate. Explain why that can be useless (base rate), and why uplift (who changes behaviour because of the offer) is the number that pays.

---
[← Digital and e-commerce](11-digital-and-e-commerce.md) · [Index](../README.md) · [Data and analytics office →](13-data-and-analytics-office.md)
