# 11. Digital and e-commerce

[← Corporate](10-corporate.md) · [Index](../README.md) · [Loyalty →](12-loyalty.md)

Digital owns the website, the app and direct NDC channels: search, shop, book, pay, manage booking, check in and board. It is where offers turn into orders, so it shares models with commercial and loyalty and feeds most first-party customer data.

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Personalised search and offer ranking | Proven | 1 |
| UC2 | Conversational booking (GenAI agent) | Emerging | 2 |
| UC3 | Search and booking anomaly and bot detection | Proven | 1 |
| UC4 | Digital identity and biometric boarding | Emerging | 3 |
| UC5 | Content and SEO generation | Proven | 1 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1, UC3, UC5 | · | · |
| **Emerging** | · | UC2 | UC4 |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* The customer funnel from search to boarding, with each use case at the step it improves.

```mermaid
flowchart TD
    SE["Search"]:::biz --> SH["Shop"]:::biz --> BO["Book and pay"]:::biz --> MB["Manage booking"]:::biz --> CI["Check in"]:::biz --> BD["Board"]:::biz
    U5["UC5: Content and SEO generation,<br/>destination pages in many languages"]:::ai -.-> SE
    U1["UC1: Personalised search and offer ranking"]:::ai -.-> SH
    U2["UC2: Conversational booking agent"]:::ai -.-> BO
    U3["UC3: Bot and fake-booking detection"]:::ai -.-> SE
    U3 -.-> BO
    U4["UC4: Digital identity and biometric boarding"]:::ai -.-> BD
    BO --> K["Look-to-book conversion,<br/>revenue per session"]:::kpi
    NT["Offers turn into orders here; models are shared<br/>with commercial and loyalty"]:::biz -.- BO
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC2 Conversational booking (GenAI agent)

```mermaid
flowchart TD
    C["Customer with a complex trip:<br/>multi-city, family"]:::biz --> A["LLM agent"]:::ai
    A -->|"calls"| API["Shopping and offer APIs"]:::data
    API -->|"the price always comes from the offer system,<br/>never from the model"| A
    A --> CF["Customer confirms before any payment"]:::rule
    CF --> K["Completion rate for complex itineraries"]:::kpi
    R["Price and fare-rule accuracy;<br/>consumer law on displayed prices"]:::rule -.- A
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/11-uc1-personalised-search-and-offer-ranking.md) · [UC2](../flows/use-cases/11-uc2-conversational-booking-genai-agent.md) · [UC3](../flows/use-cases/11-uc3-search-and-booking-anomaly-and-bot-detection.md) · [UC4](../flows/use-cases/11-uc4-digital-identity-and-biometric-boarding.md) · [UC5](../flows/use-cases/11-uc5-content-and-seo-generation.md) · [interactive explorer](../flows/index.html#11-uc1)

### UC1. Personalised search and offer ranking

- **Problem and KPI:** the same flight list for everyone. Moves look-to-book conversion and revenue per session.
- **Technique:** learning-to-rank on itineraries and bundles using session context.
- **Data:** shopping sessions, clickstream, bookings, consented profile.
- **Build vs buy:** build; your first-party data is the edge.
- **Risk and rules:** GDPR consent for profiling of EU users; cookie rules.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Conversational booking (GenAI agent)

- **Problem and KPI:** complex trips (multi-city, families) drop out of the form. Moves completion rate for complex itineraries.
- **Technique:** LLM agent that calls the shopping and offer APIs; the price always comes from the offer system, never from the model.
- **Data:** offer and order APIs, fare rules, content.
- **Build vs buy:** build on the gateway.
- **Risk and rules:** price and rule accuracy; consumer law on displayed prices; no payment by the agent without the customer’s confirmation.
- **Maturity / priority:** Emerging. Wave 2.

### UC3. Search and booking anomaly and bot detection

- **Problem and KPI:** scraping bots and fake bookings that hold seats. Moves look-to-book ratio and inventory spoilage.
- **Technique:** anomaly detection on traffic patterns.
- **Data:** API and web logs, booking holds.
- **Build vs buy:** buy bot protection, build booking-hold rules.
- **Risk and rules:** low.
- **Maturity / priority:** Proven. Wave 1.

### UC4. Digital identity and biometric boarding

- **Problem and KPI:** queues at document check and boarding. Moves boarding time.
- **Technique:** face matching against a verified travel document, inside government or airport programmes.
- **Data:** passport chip data, live face capture.
- **Build vs buy:** buy; usually led by the airport and border authority.
- **Risk and rules:** biometric data is sensitive under GDPR; Annex III excludes pure one-to-one identity verification from high-risk, but consent, retention and opt-out still apply ([Annex III, source](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3)).
- **Maturity / priority:** Emerging. Wave 3.

### UC5. Content and SEO generation

- **Problem and KPI:** destination pages in many languages. Moves organic traffic and translation cost.
- **Technique:** GenAI drafting with human review and brand guardrails.
- **Data:** destination content, brand guide, route list.
- **Build vs buy:** buy or build; low risk.
- **Risk and rules:** copyright and accuracy of travel advice (visa rules).
- **Maturity / priority:** Proven. Wave 1.

## Interview angle

an A/B test shows the new ranking lifts conversion 2% (illustrative). The CDO asks whether to roll out. Ask about test length, novelty effect, revenue per booking, and whether the lift holds on mobile and on the hub’s top markets.

---
[← Corporate](10-corporate.md) · [Index](../README.md) · [Loyalty →](12-loyalty.md)
