# Airline AI/ML use case map: visual guide

A visual guide to where AI and machine learning fit across a network airline: 13 lines of business with 5 use cases each, the shared data and AI platform they run on, how they connect across lines, a value vs feasibility matrix with a suggested first wave, and 8 case drills for AI architect practice.

It is training material. The architecture is a reference design built from industry practice, not a description of any airline's internal systems. Numbers marked **illustrative** are practice examples, not benchmarks.

Every diagram is Mermaid or SVG, so it renders on GitHub in the browser and in the mobile app. Tap a Mermaid diagram to zoom.

## The map at a glance

```mermaid
flowchart TD
    subgraph RUN["Run the airline"]
      direction TB
      L1["1 Operations"]:::biz
      L2["2 Ground services"]:::biz
      L3["3 Engineering MRO"]:::biz
      L4["4 Catering"]:::biz
      L6["6 Cargo"]:::biz
      L9["9 Crew"]:::biz
    end
    subgraph SELL["Sell and serve"]
      direction TB
      L5["5 Commercial"]:::biz
      L11["11 Digital"]:::biz
      L12["12 Loyalty"]:::biz
      L8["8 Customer support"]:::biz
    end
    subgraph BACK["Run the business"]
      direction TB
      L7["7 Finance"]:::biz
      L10["10 Corporate"]:::biz
      L13["13 Data office"]:::biz
    end
    RUN --> P["14 Shared data and AI platform"]:::ai
    SELL --> P
    BACK --> P
    P --> C["15 Cross-line chains"]:::kpi
    C --> M["16 Value vs feasibility"]:::kpi
    M --> DR["17 Weekly drills"]:::kpi
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

*The three groups are my grouping for navigation; the guide lists the lines in order 1 to 13.*

![Portfolio heatmap of 65 use cases by line of business and wave](assets/portfolio-heatmap.svg)

Across all 13 lines: 30 use cases in Wave 1, 26 in Wave 2 and 9 in Wave 3.

## Lines of business

| # | Line of business | Best visual for it | Wave 1 use cases |
|---|---|---|---|
| 1 | [Airline operations](docs/01-airline-operations.md) | Control-centre workflow + delay model flow | 3 of 5 |
| 2 | [Ground services and airport](docs/02-ground-services.md) | Three parallel turnaround streams | 2 of 5 |
| 3 | [Technical and engineering (MRO)](docs/03-engineering-mro.md) | Maintenance loop | 2 of 5 |
| 4 | [Catering services](docs/04-catering.md) | Forecast-to-trolley feedback loop | 1 of 5 |
| 5 | [Commercial: revenue management, pricing and network](docs/05-commercial.md) | Planning horizons | 3 of 5 |
| 6 | [Cargo](docs/06-cargo.md) | Shipment journey + DG hybrid pattern | 2 of 5 |
| 7 | [Finance](docs/07-finance.md) | Money flow | 2 of 5 |
| 8 | [Customer support](docs/08-customer-support.md) | Contact journey + agent sequence diagram | 4 of 5 |
| 9 | [Crew management](docs/09-crew-management.md) | Planning horizon inside hard rules | 2 of 5 |
| 10 | [Corporate: HR, legal, procurement, safety and compliance](docs/10-corporate.md) | Use cases by risk tier + hiring controls | 1 of 5 |
| 11 | [Digital and e-commerce](docs/11-digital-and-e-commerce.md) | Customer funnel | 3 of 5 |
| 12 | [Loyalty](docs/12-loyalty.md) | Member lifecycle loop | 3 of 5 |
| 13 | [Data and analytics office](docs/13-data-and-analytics-office.md) | Layered data flow | 2 of 5 |

## Cross-cutting sections

| # | Cross-cutting section | Best visual for it |
|---|---|---|
| 14 | [Shared data and AI platform](docs/14-shared-data-and-ai-platform.md) | Layered architecture (SVG) + risk-tier decision flow |
| 15 | [How use cases connect across lines](docs/15-cross-line-chains.md) | Fan-out diagram (SVG) + sequence diagram + four chain flows |
| 16 | [Value vs feasibility and a first wave](docs/16-value-vs-feasibility.md) | Quadrant matrix (SVG) + wave timeline |
| 17 | [Weekly case drill scenarios](docs/17-case-drills.md) | Drill table + practice loop |

## Infrastructure setup

The [infrastructure](infrastructure/README.md) folder builds the shared platform from section 14 as
working code: the delay, no-show, virtual agent and recovery optimiser workloads on one platform,
Docker Compose and Kubernetes files, Terraform for AWS, Azure and Google Cloud, three pipelines, and
a setup page plus nine labs that run offline with no API key.

## End-to-end flows

The [flows](flows/README.md) folder draws every one of the 65 use cases end to end on one template:
trigger, who acts and who decides, systems touched, a stage per **time horizon** with the target and
the features known (and not yet known) at that horizon, the decision gate the score changes, what is
written back into operational systems, the human in the loop and fallback, the KPIs, and the cost of a
wrong decision. Each flow has a swimlane picture and a page, and [`flows/index.html`](flows/index.html)
is an interactive explorer (turnaround sync around one aircraft, animated swimlanes, a horizon map and
side-by-side compare) that runs from your clone with no server.

![Every flight-timed AI decision on one time axis](flows/svg/horizon-map.svg)

## How to read each page

Each line of business page has the same parts, so you can compare them quickly:

1. **At a glance:** the five use cases with maturity and wave, and a maturity by wave grid.
2. **Where AI plugs into the workflow:** the line's business workflow, with each use case attached at the step it changes. The page says why that visual was chosen.
3. **Flagship pattern:** one use case drawn end to end, from data to technique, output, decision and the KPI that moves, with its guard rail.
4. **The five use cases:** six lines each, then an interview angle to practise out loud.

**Colour key:** grey = business step, blue = AI/ML use case, red = hard rule or human decision, green = outcome or KPI, amber = data. Dotted lines show where a use case plugs in.

## About the six lines and markings
Thirteen lines of business, five use cases each, then the shared platform, the cross-line flows, a priority matrix and drill scenarios. Each use case uses the same six lines so you can compare them quickly on a phone.
- **Problem and KPI:** what hurts and the number that moves.
- **Technique:** classic ML, forecasting, optimisation (operations research), computer vision, NLP, GenAI/RAG or agents.
- **Data:** the systems or feeds it needs, by type, not by vendor.
- **Build vs buy:** where a vendor product is normal and where the airline’s own data is the edge.
- **Risk and rules:** safety, privacy, fairness or regulation.
- **Maturity / priority:** Proven (in production at several airlines), Emerging (some airlines live) or Experimental. Priority is Wave 1, 2 or 3 for a typical network carrier.
Source marking: a line that says **(source)** links to a page I read. Everything else is my own architecture design, built from industry practice. No airline’s internal system is named as fact unless a source says so. Any number marked **illustrative** is an example for practice, not a benchmark.
Regulation shorthand used below:
- **PDPPL:** Qatar’s Personal Data Privacy Protection Law, Law No. 13 of 2016. Fines run from QAR 1 million to 5 million ([PwC overview](https://www.pwc.com/m1/en/services/consulting/technology/cyber-security/navigating-data-privacy-regulations/qatar-data-protection-law.html)).
- **GDPR:** applies to EU passengers and EU flights.
- **EU AI Act:** Annex III lists high-risk uses, including recruitment, worker task allocation and monitoring, biometrics, and credit or life and health insurance pricing ([EU AI Act Service Desk, Annex III](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3)).
- **EASA AI guidance:** the AI Concept Paper Issue 2, published 6 March 2024, covers Level 1 and 2 machine learning applications ([EASA](https://www.easa.europa.eu/en/newsroom-and-events/news/easa-publishes-artificial-intelligence-concept-paper-issue-2-guidance-level-1-2-machine-learning)). Level 1 is broadly assistance to a human, Level 2 human-AI teaming. Anything that touches airworthiness or flight safety also sits under the civil aviation authority (QCAA in Qatar).
Interview angle notes are short questions to practise out loud. They target evaluation to money, MLOps and drift, GenAI technique choice, regulation and the executive pitch.

## Sources

Pages read for this guide. Everything not tied to one of these is my own design.
- [IATA, AI in Aviation white paper (2018)](https://www.iata.org/contentassets/2d997082f3c84c7cba001f506edd2c2e/ai-white-paper.pdf)
- [IATA, AI initiatives for air cargo, press release, 11 March 2026](https://www.iata.org/en/pressroom/2026-releases/2026-03-11-01/)
- [IATA, Dynamic Offers programme](https://www.iata.org/en/programs/airline-distribution/retailing/dynamic-offers/)
- [EASA, AI Concept Paper Issue 2 announcement](https://www.easa.europa.eu/en/newsroom-and-events/news/easa-publishes-artificial-intelligence-concept-paper-issue-2-guidance-level-1-2-machine-learning)
- [EASA AI Roadmap presentation at ICAO APAC workshop, Nov 2025](https://www.icao.int/sites/default/files/APAC/Meetings/2025/2025%20Innovation%20Workshop/03%20-%20Presentations%20-%2020%20November%202025/EASA%20Artificial%20Intelligence%20%28AI%29%20Roadmap.pdf)
- [EU AI Act Service Desk, Annex III high-risk list](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3)
- [PwC, Qatar data protection law overview](https://www.pwc.com/m1/en/services/consulting/technology/cyber-security/navigating-data-privacy-regulations/qatar-data-protection-law.html)
- [Airbus, Vueling chooses Skywise Predictive Maintenance+, June 2023](https://www.aircraft.airbus.com/en/newsroom/press-releases/2023-06-vueling-chooses-skywise-predictive-maintenance-powered-by-the)
- [Alaska Airlines, AI for flight routes and emissions, Aug 2024](https://news.alaskaair.com/operations/how-ai-is-helping-alaska-airlines-plan-better-flight-routes-and-lower-emissions/)
- [SkyTeam, KLM deploys AI to combat food waste](https://intouch.skyteam.com/articles/klm-deploys-artificial-intelligence-to-combat-food-waste/)
- [Schiphol, Deep Turnaround: how it works](https://schiphol.nl/en/aviation-solutions/deep-turnaround-how-does-it-work)
- [Air India, generative AI virtual agent press release, Nov 2023](https://www.airindia.com/content/air-india/in/en/newsroom/press-release/air-india-successfully-deploys-airline-industry-s-first-generati.html)
- [Transportation Science, Large-scale airline crew recovery using mixed-integer optimization and supervised ML (TRID record)](https://trid.trb.org/View/2686231)
