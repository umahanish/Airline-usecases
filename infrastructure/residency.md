# Data residency in Qatar: regions, stores and where the model calls run

[Infrastructure](README.md) · [Architecture](architecture.md) · [Cloud map](cloud-map.md) · [Sizing](sizing-and-cost.md) · [Labs](labs/README.md)

Qatar's Personal Data Privacy Protection Law (PDPPL, Law No. 13 of 2016) applies to personal data
of passengers and staff, and GDPR applies to people while they are in the EU and to processing by
EU offices (the [use case map's regulation notes](../README.md#about-the-six-lines-and-markings) give
the articles and sources). PDPPL Art. 15 bars a controller from restricting cross-border flows unless
the processing breaks the law or could cause serious damage, so residency limits come from other
policies and contracts. This page is an architect's checklist, not legal advice: the privacy officer
and legal team decide what may leave the country and on what basis.

## Region choice per cloud

| Cloud | Region for this module | In Qatar? | What to check |
|---|---|---|---|
| AWS | `me-central-1` (UAE) | **No.** AWS has no Qatar region; Bahrain (`me-south-1`) is the other Gulf option | Whether storing passenger data in the UAE is allowed for your data, and on what transfer basis |
| Azure | `qatarcentral` | Yes, since 2022 ([Microsoft](https://news.microsoft.com/en-xm/2022/08/31/microsoft-opens-first-global-datacenter-region-in-qatar-bringing-new-opportunities-for-a-cloud-first-economy/)) | Each service is offered there (Managed Redis, PostgreSQL Flexible Server, the VM sizes). Microsoft announced in November 2026 that Foundry models, Azure OpenAI included, are served from infrastructure in Qatar ([Microsoft](https://news.microsoft.com/source/emea/2026/11/microsoft-and-qatars-ministry-of-communications-and-information-technology-mark-availability-of-azure-openai-service-in-foundry-in-qatar-at-mwc26-doha/)); check whether the model you need is in that list |
| Google Cloud | `me-central1` (Doha) | Yes, since March 2023, three zones ([Google](https://cloud.google.com/blog/products/infrastructure/new-google-cloud-region-now-open-in-qatar?hl=en)) | Each service is offered there; Assured Workloads has a Qatar data boundary package for stricter controls |

## Where each store keeps personal data

| Store | Personal data? | Control in this module |
|---|---|---|
| Lake: bookings | Yes in real life (here synthetic: no names, only booking features) | Region-pinned bucket, KMS key, access logs, versioning |
| Lake: flights, schedule, fleet, forecasts | No (operational and aggregated) | Same bucket |
| Model registry and artefacts | No (feature profiles are histograms, not rows) | Same bucket, checksums |
| Redis: stream, online features, cache | Flight features only; the gateway cache holds redacted prompts for one hour | Managed Redis in the region, TLS |
| PostgreSQL: claims | A one-line summary, written after redaction; no e-mail, phone, card or passport numbers | Managed PostgreSQL in the region, TLS only |
| PostgreSQL: agent events | No message text: intent, tools and hand-off only | Same |
| Logs | No raw prompts: hashes, token counts and redaction counts | Cloud logging in the region; set retention |

## Where the model calls run

This is the part teams get wrong. The cluster can be in Doha while the model call goes elsewhere.

| Cloud | Endpoint in this module | Where it can run |
|---|---|---|
| AWS | Haiku 5.5 on Bedrock's Messages-API endpoint; Opus 5.6 on `bedrock-runtime` with a `global.` inference profile | A `global.` profile can route the request to other regions. Check which models Bedrock offers in your region and whether a geography profile keeps the request in the area you need |
| Azure | Claude in your Foundry resource | Depends on the deployment type and region of that resource. Check before you put it in the ADR |
| Google Cloud | Claude on the Agent Platform (Vertex AI API) with region `global` | Claude 4.6 and later run on the `global` endpoint or a multi-region (`us`, `eu`), not in Doha |

So with Claude on any of the three, assume a prompt can be processed outside Qatar. The module's
default design keeps that safe enough for a first wave, and the ADR says when it is not:

1. **Redact before the call (built):** the gateway removes e-mail addresses, phone, card and passport
   numbers before any text leaves the platform, and screens the output too.
2. **Send policy text, not passenger records (built):** the agent sends the customer's question and the
   policy sections. Booking details and flight facts stay in the platform's own services.
3. **In-country model, when the ADR needs it:** an Azure Foundry model served from Qatar Central, or an
   open-weight model on GPUs in the region with the blueprint's vLLM tier.
4. **A recorded basis for transfer:** where data does leave, the privacy officer records why it may.

## ADR template: model endpoint and residency

```text
Title:     Model endpoint for the virtual agent (Tier 3)
Context:   Customer questions may contain personal data. PDPPL applies; GDPR for people in the EU.
Options:   (a) Claude via <cloud> with redaction  (b) in-country Foundry model  (c) self-hosted model in-region
Decision:  ...
Data sent: question text after redaction, policy sections. Not sent: booking records, contact details.
Where it runs: <regions, from the vendor's page, with the date checked>
Basis:     <recorded by the privacy officer>
Revisit:   when a use case needs passenger records in the prompt, or the vendor adds an in-country endpoint
```
