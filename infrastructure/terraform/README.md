# Terraform: the cloud underneath the airline AI platform

One root per cloud. Each builds the same platform with that cloud's own services
([cloud map](../cloud-map.md)), in the region from the [residency page](../residency.md).

| Root | Builds |
|---|---|
| `aws/` | VPC with flow logs, EKS Auto Mode with the Mountpoint for S3 add-on, ECR, KMS, the lake bucket with access logs, RDS PostgreSQL (password managed by RDS), ElastiCache Serverless for Valkey, Secrets Manager entries, one Pod Identity role per workload, a budget |
| `azure/` | Resource group, VNet with private endpoints and DNS, AKS with Cilium and the Blob CSI driver, ACR, Key Vault, an ADLS Gen2 lake with access logs, Azure Managed Redis, PostgreSQL Flexible Server (write-only password), workload identities, a budget |
| `gcp/` | VPC with NAT and private services access, regional GKE with Cloud Storage FUSE, Artifact Registry, KMS, the lake bucket with usage logs, Memorystore for Redis with TLS, Cloud SQL for PostgreSQL (write-only password), Secret Manager entries, Workload Identity Federation bindings, a budget |

```bash
cd aws                                       # or azure, gcp
cp backend.hcl.example backend.hcl           # the state bucket (lab 8, step 1)
cp terraform.tfvars.example terraform.tfvars
terraform init -backend-config=backend.hcl
terraform plan -out=tfplan                   # read it: it should only create
terraform apply tfplan
```

**Versions** (checked 28 December 2026): Terraform 1.11 or newer (write-only arguments); providers
`hashicorp/aws ~> 6.0`, `hashicorp/azurerm ~> 5.0`, `hashicorp/google ~> 8.0`; modules
`terraform-aws-modules/vpc ~> 6.0` and `terraform-aws-modules/eks ~> 21.0`. Kubernetes 1.35 on EKS
and AKS, the Regular channel on GKE. Commit the `.terraform.lock.hcl` that `terraform init` writes.

**No secrets in state.** Terraform makes the secret entries, never their values (lab 8, step 4). The
database passwords are write-only arguments on Azure and Google Cloud, passed as `TF_VAR_...`, and
RDS keeps its own on AWS. Two values are still in state, because the providers export them as
attributes: the Memorystore AUTH string (Google) and the Managed Redis access keys (Azure). ADR-07 in [architecture.md](../architecture.md)
lists moving Redis to IAM or Entra ID sign-in as a gap before production.

**What is tested:** `terraform fmt -check` and `terraform validate` on all three roots, on every pull
request (`.github/workflows/infrastructure-checks.yml`). Nothing has been applied to a real account
by the repo's checks: run `terraform plan` in your own account and read it before you apply.

**Cost:** `environment = "dev"` uses one NAT gateway, the smallest database and cache sizes, a free
AKS control plane, no high availability, and lets you destroy buckets and registries with their
contents. `prod` turns on high availability, deletion protection and longer backups.
