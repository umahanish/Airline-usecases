# Cloud map: each platform layer on your laptop, AWS, Azure and Google Cloud

[Infrastructure](README.md) · [Architecture](architecture.md) · [Residency](residency.md) · [Sizing](sizing-and-cost.md) · [Labs](labs/README.md)

**Built** means the Terraform or Kubernetes files in this module create it. **Next** means the
service you would add as the platform grows (the ADR that says when is in [architecture.md](architecture.md)).
Names were checked against the vendors' pages on 28 December 2026. Google renamed Vertex AI to
**Gemini Enterprise Agent Platform** in 2026; its API is still `aiplatform.googleapis.com`, and the
Claude client is still `AnthropicVertex`, so the code and the Terraform below did not change.

## The nine layers

| Layer | Laptop (labs 1 to 7) | AWS | Azure | Google Cloud |
|---|---|---|---|---|
| Kubernetes | Docker Compose, then kind | EKS Auto Mode (built) | AKS with Cilium (built) | GKE regional, Dataplane V2 (built) |
| 1 Streaming | Redis Streams | ElastiCache for Valkey streams (built); Amazon MSK (next) | Azure Managed Redis streams (built); Event Hubs (next) | Memorystore for Redis streams (built); Managed Service for Apache Kafka or Pub/Sub (next) |
| 2 Lake | A Docker volume | S3 with KMS, versioning, access logs, Mountpoint CSI (built) | ADLS Gen2 storage, private endpoint, access logs, Blob CSI (built) | Cloud Storage with KMS, versioning, usage logs, Cloud Storage FUSE CSI (built) |
| 2 Catalogue and lineage | The registry's lineage fields | AWS Glue Data Catalog, Lake Formation (next) | Microsoft Purview (next) | Dataplex Universal Catalog (next) |
| 3 Online features | Redis hashes `features:flight:*` | ElastiCache (built); SageMaker Feature Store (next) | Azure Managed Redis (built); Azure ML managed feature store (next) | Memorystore (built); Agent Platform feature store, formerly Vertex AI Feature Store (next) |
| 4 Model registry | `registry.json` in the lake | The lake bucket (built); SageMaker Model Registry or MLflow (next) | The lake container (built); Azure ML registry or MLflow (next) | The lake bucket (built); Agent Platform model registry or MLflow (next) |
| 4 Training | `train.py` in a container | Kubernetes Job in EKS (built); SageMaker training (next) | Kubernetes Job in AKS (built); Azure ML jobs (next) | Kubernetes Job in GKE (built); Agent Platform training (next) |
| 5 Optimisation | scipy in a service | The same service in EKS (built) | The same service in AKS (built) | The same service in GKE (built) |
| 6 LLM gateway | `gateway.py` | `gateway.py` in EKS, Pod Identity to Bedrock (built) | `gateway.py` in AKS, workload identity to Foundry (built) | `gateway.py` in GKE, Workload Identity Federation (built) |
| 6 The model | Offline provider, or Ollama | Claude on Amazon Bedrock | Claude in Microsoft Foundry | Claude on Agent Platform (Vertex AI API) |
| 7 Retrieval | BM25 in memory | Amazon OpenSearch Service or Bedrock Knowledge Bases (next) | Azure AI Search (next) | Vertex AI Search, now part of the Agent Platform family (next) |
| 8 Agent and tools | `agent.py` | The same agent in EKS (built) | The same agent in AKS (built) | The same agent in GKE (built) |
| 9 Guardrails | Gateway screens and gates | Bedrock Guardrails (next) | Azure AI Content Safety, Prompt Shields (next) | Model Armor (next) |
| Operational store | PostgreSQL container | RDS for PostgreSQL, password managed by RDS (built) | PostgreSQL Flexible Server, VNet-integrated (built) | Cloud SQL for PostgreSQL, private IP (built) |
| Secrets | `.env` file | Secrets Manager + External Secrets (built) | Key Vault + External Secrets (built) | Secret Manager + External Secrets (built) |
| Images | Local build | ECR, immutable tags, scan on push (built) | ACR Premium, private endpoint (built) | Artifact Registry, immutable tags (built) |
| Identity for pods | None needed | EKS Pod Identity, one role per service account (built) | Entra workload identity (built) | Workload Identity Federation for GKE (built) |
| Budget | Free | AWS Budgets (built) | Cost Management budget (built) | Billing budget (built, needs the billing account id) |

## The bought services in Wave 1

| Use case | Why buy | AWS | Azure | Google Cloud |
|---|---|---|---|---|
| Predictive maintenance on failure-prone components | Aircraft makers' platforms already hold fleet-wide fault data; the airline extends them with its own records ([Airbus Skywise example](https://www.aircraft.airbus.com/en/newsroom/press-releases/2023-06-vueling-chooses-skywise-predictive-maintenance-powered-by-the)) | The maker's platform; land its exports in the lake | Same | Same |
| Document AI for invoices and cargo paperwork | Extraction is a commodity; the airline's edge is the rules after it | Amazon Textract | Azure AI Document Intelligence | Document AI |

The platform's job for bought services is the same as for built ones: land the outputs in the lake,
register the vendor model's version and its evaluation, route any GenAI calls through the gateway, and
put the use case in the AI register with its risk tier.
