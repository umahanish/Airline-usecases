# 8. Customer support

[← Finance](07-finance.md) · [Index](../README.md) · [Crew management →](09-crew-management.md)

Customer support answers questions and fixes problems across call centres, chat, social media, email and airport desks: changes, refunds, baggage claims, special assistance and complaints. Air India reported its Azure OpenAI-based virtual agent handled over 6,000 queries a day by November 2023, more than 80% without a human, across about 1,300 topics in four languages ([Air India press release, source](https://www.airindia.com/content/air-india/in/en/newsroom/press-release/air-india-successfully-deploys-airline-industry-s-first-generati.html)).

## At a glance

| # | Use case | Maturity | Wave |
|---|---|---|---|
| UC1 | Virtual agent for self-service (GenAI with tools) | Proven | 1 |
| UC2 | Agent assist for human agents | Proven | 1 |
| UC3 | Complaint and claim triage (EU261 and similar) | Proven | 1 |
| UC4 | Voice of customer analytics | Proven | 2 |
| UC5 | Proactive disruption messaging and rebooking | Emerging | 1 |

**Maturity by wave** (which use cases sit where):

| | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| **Proven** | UC1, UC2, UC3 | UC4 | · |
| **Emerging** | UC5 | · | · |
| **Experimental** | · | · | · |

## Where AI plugs into the workflow

*Why this visual:* A contact journey showing which requests the virtual agent resolves, where it hands over, and how claims, proactive messages and voice of customer fit around it. The flagship is a sequence diagram of the agent's tool calls.

```mermaid
flowchart TD
    CH["Contacts: calls, chat, social,<br/>email, airport desks"]:::biz --> U1["UC1: Virtual agent with tools"]:::ai
    U1 -->|"resolved"| RS["Request resolved"]:::kpi
    U1 -->|"handover"| HA["Human agent"]:::biz
    U2["UC2: Agent assist"]:::ai -.-> HA
    HA --> RS
    CL["Compensation claims"]:::biz --> U3["UC3: Claim triage,<br/>rules engine decides eligibility"]:::ai --> RS
    EV["Delay or cancellation event"]:::data --> U5["UC5: Proactive messaging and rebooking"]:::ai
    U5 -->|"fewer inbound contacts"| CH
    CH -.-> U4["UC4: Voice of customer analytics"]:::ai --> LD["Leadership sees why<br/>satisfaction moved"]:::kpi
    PR["Wrong policy promises can be binding.<br/>Messages must match legal entitlement."]:::rule -.- U1
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## Flagship pattern: UC1 Virtual agent for self-service (GenAI with tools)

```mermaid
sequenceDiagram
    autonumber
    actor P as Passenger
    participant VA as Virtual agent (LLM)
    participant KB as Policies and fare rules (RAG)
    participant API as Booking, refund and status APIs
    participant H as Human agent
    P->>VA: Change, refund or baggage request
    VA->>VA: Identity check before any change
    VA->>KB: Retrieve the policy that applies
    KB-->>VA: Policy text
    VA->>API: Tool call (read status, quote change)
    API-->>VA: Result
    alt Inside the refund and compensation guardrails
        VA-->>P: Resolved, with the policy it used
    else Outside guardrails or unsure
        VA->>H: Clear handover with the full context
        H-->>P: Resolves the request, helped by agent assist
    end
    Note over VA,H: KPIs: containment, cost per contact, CSAT.<br/>Count resolved journeys, not containment alone.
```

## The five use cases

**End-to-end flows** (trigger, horizons, model, decision gate, write-back, cost of a wrong decision): [UC1](../flows/use-cases/08-uc1-virtual-agent-for-self-service-genai-with-tools.md) · [UC2](../flows/use-cases/08-uc2-agent-assist-for-human-agents.md) · [UC3](../flows/use-cases/08-uc3-complaint-and-claim-triage-eu261-and-similar.md) · [UC4](../flows/use-cases/08-uc4-voice-of-customer-analytics.md) · [UC5](../flows/use-cases/08-uc5-proactive-disruption-messaging-and-rebooking.md) · [interactive explorer](../flows/index.html#08-uc1)

### UC1. Virtual agent for self-service (GenAI with tools)

- **Problem and KPI:** queues for simple requests. Moves containment rate, cost per contact, customer satisfaction (CSAT).
- **Technique:** LLM agent with RAG over policies and tool calls to booking, refund and flight-status APIs; clear handover to a human.
- **Data:** fare rules, policies, FAQ, booking and order APIs.
- **Build vs buy:** build the orchestration on your LLM gateway; buy contact-centre plumbing.
- **Risk and rules:** wrong policy promises are binding in some courts; guardrails on refunds and compensation; PDPPL and GDPR for transcripts; identity checks before changes.
- **Maturity / priority:** Proven. Wave 1.

### UC2. Agent assist for human agents

- **Problem and KPI:** long handling time and inconsistent answers. Moves average handle time and first-contact resolution.
- **Technique:** live transcription, intent detection, suggested answers and an after-call summary.
- **Data:** call audio, chat logs, knowledge base, booking context.
- **Build vs buy:** often bought with the contact-centre platform.
- **Risk and rules:** call recording consent; do not score individual agents’ emotions (emotion recognition at work is prohibited under the EU AI Act since 2 February 2025, except for medical or safety reasons).
- **Maturity / priority:** Proven. Wave 1.

### UC3. Complaint and claim triage (EU261 and similar)

- **Problem and KPI:** backlog of compensation claims. Moves time to resolve and compensation paid correctly.
- **Technique:** NLP classification of claim type plus a rules engine for eligibility (delay length, cause, distance), LLM drafts the reply.
- **Data:** claim text, flight delay facts and cause codes, passenger itinerary.
- **Build vs buy:** build the eligibility rules; the regulation is rules, not ML.
- **Risk and rules:** EU261 and other passenger-rights laws; wrong denials cost reputation and fines.
- **Maturity / priority:** Proven. Wave 1.

### UC4. Voice of customer analytics

- **Problem and KPI:** leadership cannot see why satisfaction dropped. Moves NPS drivers found and fixed.
- **Technique:** topic modelling and LLM summarisation across surveys, social posts and contacts.
- **Data:** surveys, contact reasons, social media, reviews.
- **Build vs buy:** buy or build; low risk.
- **Risk and rules:** anonymise before analysis.
- **Maturity / priority:** Proven. Wave 2.

### UC5. Proactive disruption messaging and rebooking

- **Problem and KPI:** passengers learn of a cancellation at the gate. Moves inbound contact volume during disruption.
- **Technique:** event-driven agent: on a delay or cancellation, it offers re-accommodation options chosen by the recovery optimiser and sends them by app or WhatsApp.
- **Data:** disruption events, re-accommodation options, passenger contact preferences.
- **Build vs buy:** build the orchestration; this is where ops meets customer (see [section 15](15-cross-line-chains.md)).
- **Risk and rules:** messages must match what the passenger is legally entitled to.
- **Maturity / priority:** Emerging. Wave 1.

## Interview angle

containment is 80% but repeat contacts went up. Explain why containment alone is a vanity metric, and design a success measure that counts resolved journeys and refunds paid correctly.

---
[← Finance](07-finance.md) · [Index](../README.md) · [Crew management →](09-crew-management.md)
