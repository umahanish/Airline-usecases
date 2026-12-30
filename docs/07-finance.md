# 7. Finance

[← Cargo](06-cargo.md) · [Index](../README.md) · [Customer support →](08-customer-support.md)

Finance handles revenue accounting (matching every ticket coupon flown to the money received), cost control, fuel hedging, treasury, payments and the month-end close. Airline revenue accounting is unusually complex because one ticket can be sold in one currency, flown by several airlines and refunded months later. IATA’s 2018 AI white paper already listed payment fraud, agent default and undeclared payment detection as AI targets ([IATA AI white paper, source](https://www.iata.org/contentassets/2d997082f3c84c7cba001f506edd2c2e/ai-white-paper.pdf)).

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Payment fraud detection | Proven | 1 |
| UC2 | Revenue accounting reconciliation and anomaly detection | Emerging | 2 |
| UC3 | Fuel price and cost forecasting for hedging | Proven | 3 |
| UC4 | Invoice processing and accounts payable | Proven | 1 |
| UC5 | Finance copilot for close and variance commentary | Emerging | 2 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1, UC4 | · | UC3 |
| **Emerging** | · | UC2, UC5 | · |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* Where the money flows: ticket sales to revenue accounting, supplier invoices to payables, both into the close, with hedging alongside.

```mermaid
flowchart TD
    BP["Booking and payment"]:::biz --> CF["Ticket coupons flown"]:::biz --> RA["Revenue accounting:<br/>match coupons to money received"]:::biz
    INV["Supplier invoices: fuel,<br/>handling, airport charges"]:::biz --> AP["Accounts payable"]:::biz
    RA --> CL["Month-end close"]:::biz
    AP --> CL
    MK["Fuel market prices and FX"]:::data --> HG["Fuel hedging, treasury committee decides"]:::biz
    U1["UC1: Payment fraud detection"]:::ai -.-> BP
    U2["UC2: Reconciliation and anomaly detection"]:::ai -.-> RA
    U4["UC4: Invoice processing, checked against<br/>contracts and flight movements"]:::ai -.-> AP
    U3["UC3: Fuel price and cost forecasting"]:::ai -.-> HG
    U5["UC5: Finance copilot for close<br/>and variance commentary"]:::ai -.-> CL
    AU["Audit trail, a human approver for every adjustment,<br/>segregation of duties"]:::rule -.- CL
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC4 Invoice processing and accounts payable

```mermaid
flowchart TD
    D["<b>Data</b><br/>• Supplier invoices<br/>• Contracts<br/>• Flight movements"]:::data --> M["<b>Technique</b><br/>Document AI extraction, then checks against<br/>contracts and actual movements"]:::ai
    M --> O["<b>Output</b><br/>Overcharges flagged, for example<br/>a landing that never happened"]:::ai
    O --> H["<b>Decision</b><br/>An approver clears each exception"]:::rule
    H --> K["<b>KPI that moves</b><br/>Cost per invoice and overcharges caught"]:::kpi
    G["<b>Guard rail</b><br/>Segregation of duties"]:::rule -.- H
    BB["Buy extraction, build the check against ops data:<br/>that is where the money is"]:::biz -.- M
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/07-uc1-payment-fraud-detection.md) · [UC2](../flows/use-cases/07-uc2-revenue-accounting-reconciliation-and-anomaly-detection.md) · [UC3](../flows/use-cases/07-uc3-fuel-price-and-cost-forecasting-for-hedging.md) · [UC4](../flows/use-cases/07-uc4-invoice-processing-and-accounts-payable.md) · [UC5](../flows/use-cases/07-uc5-finance-copilot-for-close-and-variance-commentary.md) · [interactive explorer](../flows/index.html#07-uc1)

### UC1. Payment fraud detection

- **Problem and KPI:** stolen cards on last-minute tickets. Moves chargeback rate and false declines.
- **Technique:** real-time classification (gradient boosting) on booking and payment signals, plus graph links between bookings.
- **Data:** booking and payment attributes, device and IP signals, chargeback labels.
- **Build vs buy:** buy a fraud platform, add airline-specific features.
- **Risk and rules:** PCI DSS for card data; GDPR rules on automated decisions, so allow review of a decline.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Revenue accounting reconciliation and anomaly detection

- **Problem and KPI:** unmatched coupons and interline billing disputes. Moves revenue leakage and days to close.
- **Technique:** matching rules plus anomaly detection on fare, tax and proration errors; LLM to explain exceptions.
- **Data:** ticket and coupon records, flown data, interline billing, payment settlements.
- **Build vs buy:** buy the revenue accounting system, build the anomaly layer.
- **Risk and rules:** audit trail; every adjustment needs a human approver.
- **Maturity / priority:** Emerging. Wave 2.

### UC3. Fuel price and cost forecasting for hedging

- **Problem and KPI:** fuel is the biggest variable cost. Moves forecast error and hedge effectiveness.
- **Technique:** time-series and scenario models; decisions stay with the treasury committee.
- **Data:** market prices, schedule-based burn forecast, FX.
- **Build vs buy:** build scenarios, buy market data.
- **Risk and rules:** market-risk policy; models support, not replace, the hedge committee.
- **Maturity / priority:** Proven. Wave 3.

### UC4. Invoice processing and accounts payable

- **Problem and KPI:** thousands of supplier invoices (fuel, handling, airport charges). Moves cost per invoice and overcharges caught.
- **Technique:** document AI extraction plus checks against contracts and actual movements (did the aircraft really land there).
- **Data:** invoices, contracts, flight movements.
- **Build vs buy:** buy extraction, build the check against ops data (that is where the money is).
- **Risk and rules:** segregation of duties.
- **Maturity / priority:** Proven. Wave 1.

### UC5. Finance copilot for close and variance commentary

- **Problem and KPI:** analysts write variance notes by hand. Moves days to close.
- **Technique:** LLM drafting over governed numbers, with a text-to-SQL layer on a semantic model, never free maths by the LLM.
- **Data:** general ledger, management accounts, budget.
- **Build vs buy:** build on your gateway or use the ERP vendor’s assistant.
- **Risk and rules:** unreleased results are inside information; keep inside the company boundary.
- **Maturity / priority:** Emerging. Wave 2.

## Interview angle

the fraud model blocks 1% more fraud but declines 0.5% more good customers. Put both in money (lost fare and lifetime value versus chargebacks, illustrative) and decide the threshold in front of the CFO.

---
[← Cargo](06-cargo.md) · [Index](../README.md) · [Customer support →](08-customer-support.md)
