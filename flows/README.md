# End-to-end flows for all 65 use cases

[Index](../README.md) · [Interactive explorer](index.html) · [Data format](SCHEMA.md)

Every use case in the map, drawn from trigger to decision to the KPI it moves, with one template so any two can be compared. The airline is **Sandline Air**, a fictional network carrier with one Gulf hub, and every number is **illustrative**.

**65 flows, 287 stages, 178 model decision points, 37 on the flight timeline.**

## How to read a flow

Each flow is a swimlane: the columns are **time horizons** and the rows answer the same seven questions at every horizon.

| Lane | Question |
|---|---|
| Who acts | Which role acts, and what happens |
| Systems | Operational systems read or written (PSS, DCS, AODB, BRS, MIS and so on, by type) |
| Data in | Feeds that have arrived by this horizon |
| Features | ✓ known at this horizon, ✗ not known yet (using it in training is target leakage) |
| Model | The target predicted **at this horizon**, the technique and the score |
| Decision gate | The decision the score changes, with the ✓ pass and ✗ fail action |
| Writes back | What goes back into operational systems |

Under the lanes: the KPIs that move, the **cost of a wrong decision** (false positive vs false negative, and the threshold rule that follows), and the human in the loop and fallback.

**Why horizons matter:** the same business question needs a different model at each horizon. No-show at T-30d predicts flight-level show-ups for overbooking; at T-24h it predicts whether a checked-in passenger fails to board, for upgrades and standby; at T-45m it predicts who will not reach the gate. Different target, different features, different decision. See [05 UC3](use-cases/05-uc3-no-show-and-overbooking-model.md).

## The interactive explorer

[`index.html`](index.html) is a single static page (no server, no build, no internet needed). Open it in a browser from your clone, or publish the repo with GitHub Pages. It has four views:

1. **Turnaround sync:** an aircraft in the middle and all 13 lines of business around it. Press play to move from a year before departure to after arrival and watch which lines are making AI decisions at each moment.
2. **Flow explorer:** the swimlane for any use case, animated stage by stage, with its horizon ladder.
3. **Horizon map:** every flight-timed decision on one time axis.
4. **Compare:** two flows side by side on the same template.

Deep links work: `index.html#05-uc3` opens that flow.

## Horizon map

![Every flight-timed AI decision on one time axis](svg/horizon-map.svg)

## All flows by line of business

### 1. Airline operations

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Delay and disruption prediction](use-cases/01-uc1-delay-and-disruption-prediction.md) | Day-before plan → Day of operations → Turnaround → Airborne → After the day | Flight | 1 | Tier 4 | False negative |
| [UC2 Disruption recovery optimisation](use-cases/01-uc2-disruption-recovery-optimisation.md) | Disruption detected → Recovery options → Controller approval → Passenger recovery → Post-event review | Flight | 2 | Tier 4 | False negative |
| [UC3 Flight route and fuel optimisation](use-cases/01-uc3-flight-route-and-fuel-optimisation.md) | Route outlook → Flight plan build → Dispatch briefing → In flight → Post flight | Flight | 1 | Tier 1 | False positive |
| [UC4 Fuel uplift prediction](use-cases/01-uc4-fuel-uplift-prediction.md) | Plan fuel → Final weight → Captain decision → Post flight | Flight | 1 | Tier 1 | False negative |
| [UC5 OCC copilot (GenAI)](use-cases/01-uc5-occ-copilot-genai.md) | Content refresh → Shift briefing → Live question → Shift handover → Weekly evaluation | Business | 2 | Tier 1 | False positive |

### 2. Ground services and airport

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Turnaround monitoring with computer vision](use-cases/02-uc1-turnaround-monitoring-with-computer-vision.md) | Turn plan → On stand → Close-out → Pushback → Per-stand monitoring | Flight | 2 | Tier 4 | False negative |
| [UC2 Ground staff and equipment rostering](use-cases/02-uc2-ground-staff-and-equipment-rostering.md) | Season plan → Roster build → Day before → Day of operations → Roster review | Business | 1 | Tier 2 | False negative |
| [UC3 Baggage mishandling prediction](use-cases/02-uc3-baggage-mishandling-prediction.md) | Bag tagged at origin → Inbound airborne → Sort and make-up → Hold close → After arrival | Flight | 1 | Tier 4 | False negative |
| [UC4 Passenger flow and queue forecasting](use-cases/02-uc4-passenger-flow-and-queue-forecasting.md) | Week ahead → Day before → Live operations → Weekly review | Business | 2 | Tier 4 | False negative |
| [UC5 Load control and weight-and-balance assistant](use-cases/02-uc5-load-control-and-weight-and-balance-assistant.md) | Early load plan → Check-in progress → Final load sheet → Last-minute changes → After departure | Flight | 3 | Tier 1 | False negative |

### 3. Technical and engineering (MRO)

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Predictive maintenance on aircraft systems](use-cases/03-uc1-predictive-maintenance-on-aircraft-systems.md) | Fleet health watch → Alert triage → In-flight fault → Fix and sign-off → Learning loop | Business | 1 | Tier 1 | False negative |
| [UC2 Spare parts demand forecasting](use-cases/03-uc2-spare-parts-demand-forecasting.md) | Annual stock plan → Replenishment → Alert-driven move → AOG event → Quarterly review | Business | 2 | Tier 4 | False negative |
| [UC3 Technical log and defect text mining](use-cases/03-uc3-technical-log-and-defect-text-mining.md) | Entry written → Repeat check → Fleet reliability → Learning loop | Business | 1 | Tier 1 | False negative |
| [UC4 Engineer troubleshooting assistant (GenAI)](use-cases/03-uc4-engineer-troubleshooting-assistant-genai.md) | Fault reported → Fault isolation → Fix or defer → Fix review | Flight | 2 | Tier 1 | False positive |
| [UC5 Visual inspection (drones and borescope images)](use-cases/03-uc5-visual-inspection-drones-and-borescope-images.md) | Inspection trigger → Scan and detect → Engineer assessment → Borescope trend → Learning loop | Business | 3 | Tier 1 | False negative |

### 4. Catering services: meals, kitchen and waste

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Meal quantity forecasting](use-cases/04-uc1-meal-quantity-forecasting.md) | Early estimate → Check-in opens → Final load count → Top-up window → After the flight | Flight | 1 | Tier 4 | False negative |
| [UC2 Meal choice prediction](use-cases/04-uc2-meal-choice-prediction.md) | Menu cycle set → Production plan → Final load → After the flight | Flight | 2 | Tier 4 | False negative |
| [UC3 Pre-order and personalised menu](use-cases/04-uc3-pre-order-and-personalised-menu.md) | Pre-order opens → Pre-order reminder → Pre-order cut-off → Onboard service → Learning loop | Flight | 2 | Tier 3 | False positive |
| [UC4 Kitchen production and procurement planning](use-cases/04-uc4-kitchen-production-and-procurement-planning.md) | Ingredient order → Production plan → Final adjustment → Spoilage review | Flight | 2 | Tier 4 | False negative |
| [UC5 Waste measurement with computer vision](use-cases/04-uc5-waste-measurement-with-computer-vision.md) | Trolley tagged → Unloading line → Flight labels → Monthly audit | Flight | 3 | Tier 4 | False positive |

### 5. Commercial: revenue management, pricing and network

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Demand forecasting for revenue management](use-cases/05-uc1-demand-forecasting-for-revenue-management.md) | Booking opens → Booking window → Close-in → Post departure | Flight | 1 | Tier 4 | False negative |
| [UC2 Continuous and dynamic pricing](use-cases/05-uc2-continuous-and-dynamic-pricing.md) | Price rules set → Shopping request → Daily review | Flight | 2 | Tier 3 | Balanced |
| [UC3 No-show and overbooking model](use-cases/05-uc3-no-show-and-overbooking-model.md) | Booking and RM → Check-in and bag → Gate and standby → After departure | Flight | 1 | Tier 4 | False positive |
| [UC4 Ancillary offer and bundle personalisation](use-cases/05-uc4-ancillary-offer-and-bundle-personalisation.md) | Booking path → Check-in → Learning loop | Flight | 1 | Tier 3 | Balanced |
| [UC5 Network and schedule planning simulation](use-cases/05-uc5-network-and-schedule-planning-simulation.md) | Scenario build → Slots and approval → Season review | Flight | 2 | Tier 4 | False positive |

### 6. Cargo: capacity, pricing, acceptance and build-up

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Cargo capacity and demand forecasting](use-cases/06-uc1-cargo-capacity-and-demand-forecasting.md) | Sales window → Booking close-in → Final capacity → Final load sheet → After departure | Flight | 1 | Tier 4 | False positive |
| [UC2 Cargo dynamic pricing and spot quotes](use-cases/06-uc2-cargo-dynamic-pricing-and-spot-quotes.md) | Rate rules set → Spot quote → Close-in space → Weekly review | Flight | 2 | Tier 4 | Balanced |
| [UC3 Document and declaration extraction](use-cases/06-uc3-document-and-declaration-extraction.md) | Documents received → Cross-check → Advance filing → Warehouse acceptance → Correction loop | Flight | 1 | Tier 4 | False negative |
| [UC4 Dangerous goods and special cargo checks](use-cases/06-uc4-dangerous-goods-and-special-cargo-checks.md) | Booking screen → Declaration check → Physical acceptance → Load planning → Occurrence review | Flight | 2 | Tier 1 | False negative |
| [UC5 ULD build-up optimisation](use-cases/06-uc5-uld-build-up-optimisation.md) | Pre-plan → Build-up → Weigh and check → Load plan → Volume review | Flight | 3 | Tier 1 | False positive |

### 7. Finance: fraud, revenue accounting, fuel, payables and close

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Payment fraud detection](use-cases/07-uc1-payment-fraud-detection.md) | Payment at booking → Manual review → Before the flight → Chargeback labels | Flight | 1 | Tier 2 | Balanced |
| [UC2 Revenue accounting reconciliation and anomaly detection](use-cases/07-uc2-revenue-accounting-reconciliation-and-anomaly-detection.md) | Sale reported → Coupon flown → Exception explained → Interline billing → Month-end close | Flight | 2 | Tier 4 | False negative |
| [UC3 Fuel price and cost forecasting for hedging](use-cases/07-uc3-fuel-price-and-cost-forecasting-for-hedging.md) | Volume forecast → Price scenarios → Hedge committee → Cost forecast → Quarterly review | Business | 3 | Tier 4 | Balanced |
| [UC4 Invoice processing and accounts payable](use-cases/07-uc4-invoice-processing-and-accounts-payable.md) | Invoice received → Contract match → Check against ops → Approval and posting → Recovery review | Business | 1 | Tier 4 | False negative |
| [UC5 Finance copilot for close and variance commentary](use-cases/07-uc5-finance-copilot-for-close-and-variance-commentary.md) | Ledger locked → Variance query → Draft commentary → Review and sign-off → After close | Business | 2 | Tier 4 | False positive |

### 8. Customer support

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Virtual agent for self-service (GenAI with tools)](use-cases/08-uc1-virtual-agent-for-self-service-genai-with-tools.md) | Manage booking → Day of travel → After arrival → Quality review | Flight | 1 | Tier 3 | False positive |
| [UC2 Agent assist for human agents](use-cases/08-uc2-agent-assist-for-human-agents.md) | Contact connects → Live conversation → Wrap-up → Weekly review | Business | 1 | Tier 3 | False positive |
| [UC3 Complaint and claim triage (EU261 and similar)](use-cases/08-uc3-complaint-and-claim-triage-eu261-and-similar.md) | Disruption closed → Claim received → Decision and reply → Audit | Flight | 1 | Tier 3 | False negative |
| [UC4 Voice of customer analytics](use-cases/08-uc4-voice-of-customer-analytics.md) | Daily ingest → Weekly topics → Monthly drivers → Fix check | Business | 2 | Tier 4 | Balanced |
| [UC5 Proactive disruption messaging and rebooking](use-cases/08-uc5-proactive-disruption-messaging-and-rebooking.md) | Early warning → Disruption published → Passenger replies → Care and rights → Review | Flight | 1 | Tier 3 | False positive |

### 9. Crew management

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Pairing and rostering optimisation](use-cases/09-uc1-pairing-and-rostering-optimisation.md) | Pairing build → Roster build → Roster changes → Month review | Flight | 1 | Tier 2 | False positive |
| [UC2 Crew recovery on the day of operations](use-cases/09-uc2-crew-recovery-on-the-day-of-operations.md) | Day before → Day of operations → Report time → After ops | Flight | 2 | Tier 2 | False negative |
| [UC3 Standby and reserve crew sizing](use-cases/09-uc3-standby-and-reserve-crew-sizing.md) | Season plan → Roster month → Day before → Review | Flight | 1 | Tier 4 | False negative |
| [UC4 Fatigue risk modelling](use-cases/09-uc4-fatigue-risk-modelling.md) | Pairing design → Roster check → Duty extension → Fatigue reports | Flight | 2 | Tier 1 | False negative |
| [UC5 Crew self-service assistant (GenAI)](use-cases/09-uc5-crew-self-service-assistant-genai.md) | Question asked → Rule answer → Swap request → Monthly review | Business | 2 | Tier 4 | False positive |

### 10. Corporate: HR, legal, procurement, safety and compliance

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Safety report analytics](use-cases/10-uc1-safety-report-analytics.md) | Report filed → Weekly trends → Review board → Mitigation check | Business | 1 | Tier 1 | False negative |
| [UC2 Contract review and obligation tracking](use-cases/10-uc2-contract-review-and-obligation-tracking.md) | Contract loaded → Monthly performance → Renewal window → Legal question | Business | 2 | Tier 4 | False negative |
| [UC3 Spend analytics and supplier risk](use-cases/10-uc3-spend-analytics-and-supplier-risk.md) | Spend posted → Monthly review → Supplier risk watch → Quarterly review | Business | 3 | Tier 4 | False negative |
| [UC4 HR knowledge assistant and policy search](use-cases/10-uc4-hr-knowledge-assistant-and-policy-search.md) | Question asked → Policy answer → Own record or request → Monthly review | Business | 2 | Tier 4 | False positive |
| [UC5 Recruitment screening and training analytics](use-cases/10-uc5-recruitment-screening-and-training-analytics.md) | Governance first → Application screen → Assessment and offer → Training analytics → Fairness audit | Business | 3 | Tier 2 | False negative |

### 11. Digital and e-commerce

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Personalised search and offer ranking](use-cases/11-uc1-personalised-search-and-offer-ranking.md) | Early shopping → Signed-in shopping → Close-in shopping → Manage booking → A/B review | Flight | 1 | Tier 3 | Balanced |
| [UC2 Conversational booking (GenAI agent)](use-cases/11-uc2-conversational-booking-genai-agent.md) | Trip described → Options offered → Confirm and pay → Handoff or change → Quality review | Flight | 2 | Tier 3 | False positive |
| [UC3 Search and booking anomaly and bot detection](use-cases/11-uc3-search-and-booking-anomaly-and-bot-detection.md) | Search traffic → Booking hold made → Close-in holds → After departure | Flight | 1 | Tier 4 | False positive |
| [UC4 Digital identity and biometric boarding](use-cases/11-uc4-digital-identity-and-biometric-boarding.md) | Enrolment and consent → Bag drop → Biometric boarding → Template deletion → Accuracy and fairness | Flight | 3 | Tier 2 | False positive |
| [UC5 Content and SEO generation](use-cases/11-uc5-content-and-seo-generation.md) | Content plan → Draft written → Fact and advice check → Translate and publish → Performance review | Business | 1 | Tier 3 | False positive |

### 12. Loyalty

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Member churn and tier-drop prediction](use-cases/12-uc1-member-churn-and-tier-drop-prediction.md) | Tier review minus 90d → Monthly churn scoring → After a disruption → Offer selection → Outcome review | Business | 1 | Tier 4 | False negative |
| [UC2 Next best offer for earn and burn](use-cases/12-uc2-next-best-offer-for-earn-and-burn.md) | Weekly campaign build → In-app moment → Miles near expiry → Learning review | Business | 2 | Tier 3 | False positive |
| [UC3 Breakage and liability forecasting](use-cases/12-uc3-breakage-and-liability-forecasting.md) | Miles issued → Month-end close → Rule change test → Audit back-test | Business | 2 | Tier 4 | False positive |
| [UC4 Loyalty fraud and account takeover](use-cases/12-uc4-loyalty-fraud-and-account-takeover.md) | Login → Profile change → Redemption or transfer → Ring scan → Appeal and feedback | Business | 1 | Tier 4 | Balanced |
| [UC5 Service recovery after disruption](use-cases/12-uc5-service-recovery-after-disruption.md) | Disruption known → Gesture on the day → After arrival → Recovery outcome | Flight | 1 | Tier 3 | False negative |

### 13. Data and analytics office

| Flow | Stages | Clock | Wave | Risk | Costlier error |
|---|---|---|---|---|---|
| [UC1 Customer 360 and identity resolution](use-cases/13-uc1-customer-360-and-identity-resolution.md) | Record arrives → Pair scoring → Steward review → Purpose check → Match quality audit | Business | 1 | Tier 4 | False positive |
| [UC2 Data quality monitoring](use-cases/13-uc2-data-quality-monitoring.md) | Batch lands → Distribution check → Incident triage → Threshold tuning | Business | 1 | Tier 4 | False negative |
| [UC3 Natural-language analytics (text-to-SQL)](use-cases/13-uc3-natural-language-analytics-text-to-sql.md) | Question asked → Query written → Answer shown → Golden question test | Business | 2 | Tier 4 | False positive |
| [UC4 Metadata, lineage and catalogue enrichment](use-cases/13-uc4-metadata-lineage-and-catalogue-enrichment.md) | Table registered → PII tagging → Steward sign-off → Lineage and usage | Business | 2 | Tier 4 | False negative |
| [UC5 Synthetic and privacy-preserving data](use-cases/13-uc5-synthetic-and-privacy-preserving-data.md) | Request approved → Generate → Privacy test → End of use | Business | 3 | Tier 4 | False positive |

## Practise with the flows

Five drills that use the template, each about ten minutes out loud:

1. **Leakage hunt:** open any flow, cover the *Not yet known* column and name what would leak if a junior data scientist trained on the full history table.
2. **Same question, new horizon:** pick a flow with three model stages and explain why one model cannot serve all three (target, features, decision, latency).
3. **Threshold from money:** take the cost of a wrong decision and turn it into an alert threshold, then say what you would measure after go-live.
4. **Fallback day:** the model is down at the busiest horizon. Walk through the fallback and who notices first.
5. **Chain it:** follow *Connected flows* from one use case through three others and say which event or data product each hand-off needs.

## How these files are made

The flows are data, not drawings. Each line of business has one JSON file in [`data/`](data/), checked against the rules in [SCHEMA.md](SCHEMA.md). [`tools/build_flows.py`](tools/build_flows.py) writes every page, every SVG and the explorer's data file from it, and the `flows-checks` workflow fails a pull request if the data breaks a rule or a generated file is out of date. To change a flow, edit its JSON and run `python3 flows/tools/build_flows.py`.
