# 18. Drill refresher: the five focus areas

[← Case drills](17-case-drills.md) · [Index](../README.md)

One screen per focus area from the skills check: evaluation to money, drift and retraining, GenAI technique choice, regulation, and the executive pitch, plus how to answer out loud. Every money figure is **illustrative** practice data, not airline data. Facts checked on 30 December 2026; sources are at the end.

```mermaid
flowchart LR
    E["Evaluation<br/>to money"]:::kpi --> D["Drift and<br/>retraining"]:::ai --> G["GenAI<br/>technique choice"]:::ai --> R["Regulation<br/>map"]:::rule --> P["Executive<br/>pitch"]:::kpi
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

## Read before the first drill

The first drill in [section 17](17-case-drills.md) is the fog morning at the hub: 40 flights two hours late, one joined-up response across seven lines. Read these five pages in this order, about an hour in all.

1. [15. How use cases connect across lines](15-cross-line-chains.md): the disruption chain is the drill's skeleton. Learn the rule "publish the event once, each line approves its own change".
2. [1. Airline operations](01-airline-operations.md): delay prediction and recovery optimisation, the two models that start the chain.
3. [14. Shared data and AI platform](14-shared-data-and-ai-platform.md): event streaming, feature store, MLOps and the four risk tiers. Expect a question on which monitor fires first.
4. [8. Customer support](08-customer-support.md): proactive messaging, the virtual agent and claim triage. This is where write access and guardrails come up.
5. [9. Crew management](09-crew-management.md): crew recovery and legality, plus why an AI that allocates tasks to named crew can be EU AI Act high-risk.

## 1. Evaluation to money: the no-show model

The higher-precision threshold earns QAR 8,500 more per flight, even though it catches fewer no-shows. Recall alone would have picked the wrong one.

![No-show model: money at two thresholds](../assets/noshow-threshold-money.svg)

Setup: 300 passengers booked, 30 do not show. Each no-show the model flags lets us sell that seat again for **QAR 1,800**. Each flagged passenger who does show up and finds no seat costs **QAR 2,500** in compensation, rebooking, hotel and goodwill.

| Threshold | Flagged | Right (TP) | Wrong (FP) | Missed (FN) | Precision | Recall | Net per flight (QAR) |
|---|---|---|---|---|---|---|---|
| A: 0.3 | 36 | 27 | 9 | 3 | 75% | 90% | 27 × 1,800 − 9 × 2,500 = 26,100 |
| B: 0.7 | 24 | 22 | 2 | 8 | 92% | 73% | 22 × 1,800 − 2 × 2,500 = 34,600 |

At 20 such flights a day, B is worth 8,500 × 20 × 365 = about **QAR 62 million a year** more than A.

```mermaid
flowchart LR
    S["Calibrated no-show<br/>probability p"]:::ai --> Q{"p above 0.58?<br/>2,500 ÷ (1,800 + 2,500)"}:::rule
    Q -->|"yes"| Y["Count the seat as<br/>free to resell"]:::kpi
    Q -->|"no"| N["Keep the seat<br/>for the passenger"]:::biz
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
```

- **Say to the CFO:** "We set the cut-off where one more flag stops paying for itself, about 58% probability, not where the model scores best on paper."
- **Accuracy trap:** a model that says "everyone shows up" is 90% accurate and earns nothing.
- **What moves the numbers:** gate volunteers lower the cost of a wrong flag; a lost Gold member raises it. Ask finance for both before you defend a threshold.
- **Chain bonus:** the same forecast cuts meal waste and frees belly cargo space ([no-show flow](../flows/use-cases/05-uc3-no-show-and-overbooking-model.md)), so count that value once, in the commercial case.

## 2. Drift and retraining checklist

Input drift fires first, labels confirm it later, and no new model goes live without beating the current one in shadow. For no-shows the true label arrives only at departure; for delays, minutes after landing.

```mermaid
flowchart TD
    M1["1 Data drift<br/>PSI or KS per feature"]:::data --> M2["2 Prediction drift<br/>share flagged moves"]:::ai --> M3["3 Label drift<br/>actual vs predicted rate"]:::ai --> M4["4 Business KPI drift<br/>denied boardings, empty seats"]:::kpi
    M1 --> T{"Trigger rule met?<br/>e.g. PSI above 0.2 for 7 days"}:::rule
    M3 --> T
    T -->|"yes"| RT["Retrain on a recent window<br/>leave out one-off events"]:::ai
    RT --> SH["Champion vs challenger<br/>in shadow"]:::ai --> CA["Canary on a few routes"]:::ai --> G{"Money metric better?"}:::rule
    G -->|"yes"| PR["Promote and log it"]:::kpi
    G -->|"no"| RB["Keep champion<br/>one-click rollback"]:::biz
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
    classDef data fill:#fef7e0,stroke:#b06000,color:#3b2500
```

**Before go-live**

- [ ] Owner, retraining trigger and rollback plan written in the AI register
- [ ] Features served from the feature store, so training and live scoring compute them the same way
- [ ] Baseline saved: feature distributions, score distribution, precision and recall at the chosen threshold

**Retrain safely**

- [ ] Trigger on a rule, such as PSI above 0.2 on a top feature for 7 days or calibration error above an agreed limit, not on a calendar alone
- [ ] Retrain on a recent window and check for one-off events (a strike, a fog week) that should be left out
- [ ] Champion and challenger in shadow on live traffic, then a canary on a few routes
- [ ] Promote only if the money metric from section 1 improves, not only AUC
- [ ] Keep the last good model in the registry for one-click rollback, and log every promotion

Interview line: "After the new runway opened, delay inputs shifted first, so data drift fired, prediction drift followed, and we confirmed with labels a week later before promoting the challenger."

## 3. Fine-tune vs RAG vs GraphRAG vs rules

For fare rules that change every month, put the structured rules in a lookup the model calls as a tool, put the policy text in RAG with revision dates, and fine-tune nothing. GraphRAG is not faster: it is usually the slowest and most expensive of the four.

```mermaid
flowchart TD
    Q1{"Is the answer structured?<br/>fee, allowance, refund rule"}:::rule -->|"yes"| A1["Rules lookup<br/>called as a tool"]:::kpi
    Q1 -->|"no"| Q2{"Is it in text<br/>that changes?"}:::rule
    Q2 -->|"yes"| A2["RAG with<br/>revision dates"]:::kpi
    Q2 -->|"no"| Q3{"Does it need links<br/>across many documents?"}:::rule
    Q3 -->|"yes"| A3["GraphRAG:<br/>price it first"]:::ai
    Q3 -->|"no"| Q4{"Style, format or<br/>a fixed narrow task?"}:::rule
    Q4 -->|"yes"| A4["Fine-tune<br/>a small model"]:::ai
    Q4 -->|"no"| A5["Prompt a general model<br/>and evaluate"]:::biz
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
```

| Approach | Best for | New rules next month | Speed per answer | Cost | Cites the source? |
|---|---|---|---|---|---|
| Rules lookup | Exact answers: change fee, refund, baggage allowance | Load the new table, same day | Milliseconds | Lowest | Yes, the rule ID |
| RAG over policy text | Wording, exceptions, "what does the policy say" | Re-index changed documents | One retrieval step added | Low to medium | Yes, document and revision |
| GraphRAG | Questions linking many documents, or "summarise all themes" | Rebuild graph and summaries | Slower: graph steps and more model calls | High | Yes, harder to trace |
| Fine-tuning | Tone, format, a narrow classifier | Retrain every month | Fast at query time | Training cost each change | No, facts sit in the weights |

- **The latency correction:** GraphRAG spends heavily at indexing and, for global questions, at query time. Microsoft reports its LazyGraphRAG indexes at 0.1% of full GraphRAG's cost (the same as vector RAG) and answers global queries at over 700 times lower cost than GraphRAG Global Search ([Microsoft Research, Nov 2024](https://microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost)).
- **Why not fine-tune for fresh facts:** a model trained in January still "knows" January's fees in February, and cannot show which revision it used.

## 4. Regulation map

Name three laws for any passenger or staff AI at a Qatar airline: PDPPL at home, GDPR for people in the EU, and the EU AI Act when the system or its output reaches the EU. QCAA and QCAR are aviation safety rules, not privacy law.

```mermaid
flowchart TD
    S["AI use case"]:::biz --> P{"Personal data?"}:::rule
    P -->|"yes"| PD["Qatar PDPPL<br/>consent or lawful purpose, Art. 16 permit for special data"]:::rule
    P --> E{"Person in the EU, or<br/>processed by an EU office?"}:::rule
    E -->|"yes"| GD["GDPR<br/>location counts, not passport"]:::rule
    S --> A{"Deployer in the EU, or<br/>output used in the EU?"}:::rule
    A -->|"yes"| H{"Annex III use?<br/>recruitment, crew task allocation, biometrics"}:::rule
    H -->|"yes"| HR["EU AI Act high-risk<br/>duties from 2 Dec 2027"]:::rule
    S --> F{"Touches airworthiness<br/>or flight safety?"}:::rule
    F -->|"yes"| EA["EASA guidance and QCAA<br/>human stays in charge"]:::rule
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
```

| Rule | When it reaches the airline | What it asks of the AI design | Penalties and key dates |
|---|---|---|---|
| Qatar PDPPL, Law No. 13 of 2016 | Any personal data the airline processes | Consent or lawful purpose (Art. 4); objection and erasure (Art. 5); a permit for health, religion, children and similar data (Art. 16); breach notice if serious damage (Art. 14) | Up to QAR 1 million or 5 million depending on the article (Arts. 23 to 25); NCSA runs the regulator |
| GDPR | EU offices and stations (Art. 3(1)); selling to or tracking people while they are in the EU (Art. 3(2)) | Lawful basis, impact assessment for high-risk processing, rights over automated decisions, EU representative if no EU establishment | In force since 2018 |
| EU AI Act | Deployer established or located in the EU, or output used in the EU (Art. 2) | Annex III high-risk: risk management, human oversight, logging, bias tests | Bans since 2 Feb 2025, including emotion recognition at work; Annex III duties from 2 Dec 2027; Annex I products from 2 Aug 2028 |
| EASA AI guidance and QCAA | Airworthiness, maintenance or flight safety | Human stays in charge at Level 1 and 2; certification evidence | Concept Paper Issue 2, March 2024 |

Drill shortcut: cabin crew recruitment (week 6) hits all three privacy and AI rules at once, so it is the example to practise naming them in one breath. Article-level detail is in the [regulation notes](../README.md#about-the-six-lines-and-markings).

## 5. Executive pitch template

Five minutes, six parts, and the ask comes in the first minute, not the last. Example lines use the illustrative no-show numbers above.

```mermaid
flowchart LR
    A1["1 The ask<br/>30 seconds"]:::kpi --> A2["2 Problem<br/>in money"]:::biz --> A3["3 Fix in<br/>one sentence"]:::ai --> A4["4 Value<br/>with a low case"]:::kpi --> A5["5 Risks and<br/>controls"]:::rule --> A6["6 90-day<br/>proof point"]:::kpi
    classDef biz fill:#f1f3f4,stroke:#5f6368,color:#202124
    classDef ai fill:#e8f0fe,stroke:#1a73e8,color:#0b1f3a
    classDef rule fill:#fce8e6,stroke:#c5221f,color:#3c0a07
    classDef kpi fill:#e6f4ea,stroke:#137333,color:#0b2e14
```

1. **The ask:** "I am asking for QAR 4 million and two data engineers for 90 days, approved this month."
2. **The problem in money:** "Empty seats from no-shows and denied boardings cost us an estimated QAR 150 million a year."
3. **The fix in one sentence:** "A calibrated no-show forecast per passenger, reused for overbooking, meal counts and belly cargo."
4. **Value, with a low case:** "QAR 60 million a year expected, QAR 25 million if adoption is slow; payback inside the first year."
5. **Risks and controls:** "Wrong flags hurt top members, so Gold and above are never overbooked; privacy reviewed under PDPPL and GDPR; rollback in one click."
6. **The 90-day proof point:** "On 20 Doha routes by 31 March, denied boardings flat and spoilage down 10%, or we stop."

Close by repeating the ask word for word, then stop talking.

## 6. How to answer out loud

A hiring panel scores your reasoning, not your conclusion, so give each answer in four to six full sentences in this order: context, options, decision, why (with a figure), risk and control, next step.

Example: "Operations needs fewer missed connections on fog days, and each one costs us about QAR 1,500. We could add buffer time, buy a vendor tool, or build a delay model on our own movement data. I would build the model, because our data is the edge and it feeds six other lines. The risk is drift after schedule changes, so data drift alerts and a shadow challenger come with it. On Monday I would agree the event schema with the operations control centre."

## Sources

Pages opened on 30 December 2026. Everything else is practice material and my own guidance.

- [Al Meezan, Law No. 13 of 2016 on Personal Data Privacy Protection, official text and English translation](https://almeezan.qa/legislations/law/2016/13/general)
- [EDPB, Guidelines 3/2018 on the territorial scope of the GDPR](https://www.edpb.europa.eu/system/files/documents/files/file1/edpb_guidelines_3_2018_territorial_scope_after_public_consultation_en_1.pdf)
- [EU AI Act Service Desk, Article 2 scope](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-2)
- [Regulation (EU) 2026/1744, Digital Omnibus on AI](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ%3AL_202601744)
- [European Commission, guidelines on prohibited AI practices](https://ai-act-service-desk.ec.europa.eu/sites/default/files/2026-01/guide-prohibited_en.pdf)
- [Microsoft Research, LazyGraphRAG, Nov 2024](https://microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost)
