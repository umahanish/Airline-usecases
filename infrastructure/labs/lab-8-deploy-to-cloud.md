# Lab 8: Deploy to AWS, Azure or Google Cloud

[Labs](README.md) · previous: [Lab 7](lab-7-kubernetes-kind.md) · next: [Lab 9 Architect review](lab-9-architect-review.md)

**Goal:** the platform in one cloud, in the region your residency ADR chose, with workload identity
and no keys, then removed again the same day. **Time:** 2 to 3 hours. **Needs:** lab 7 passed; a
cloud account you may spend money in (never a company production account); Terraform, the cloud's
CLI, kubectl and Helm.

> [!WARNING]
> **This lab costs real money.** The cluster, the NAT gateway, the managed database and the managed
> Redis cost money every hour they exist, used or not. Set the budget (Terraform does), use
> `environment = "dev"`, apply in one cloud only, and run step 10 before you stop for the day.

The steps were written and the files checked offline (`terraform validate`, rendered manifests); they
have not been applied to a real account by the repo's checks. Read your `terraform plan` before you apply.

## Before you start: model access

| Cloud | Do this first |
|---|---|
| AWS | In the Bedrock console for `me-central-1`, request access to Claude Haiku 5.5 and Claude Opus 5.6, and check which inference profile ids it offers |
| Azure | In Microsoft Foundry, deploy Claude Haiku 5.5 and Claude Opus 5.5 in a resource you may use; keep its resource id for `foundry_account_id` |
| Google Cloud | In the Agent Platform's model garden (formerly Vertex AI), enable Claude Haiku 5.5 and Claude Opus 5.6 for your project |

Opus 5.6 needs 30-day data retention on every platform. Put that, and where the endpoint runs, in the
residency ADR ([residency.md](../residency.md)) before customers' questions go to it.

## Steps

Pick one cloud and use its folder in every step: `aws`, `azure` or `gcp`.

**1. Make a state bucket once.** The blueprint's bootstrap roots in the
[Agentic System Design](https://github.com/umahanish/Agentic-System-Design) repo
(`production-llm-blueprint/terraform/<cloud>/bootstrap`) make one with locking and GitHub OIDC; run
them with `-var name=airline-ai`. Or create a private, versioned bucket by hand.

**2. Fill in the variables:**

```bash
cd infrastructure/terraform/aws        # or azure, gcp
cp backend.hcl.example backend.hcl
cp terraform.tfvars.example terraform.tfvars   # then edit both
```

On Azure and Google Cloud, give the database password through the environment, so it is in no file
and, because it is write-only, never in the state:

```bash
export TF_VAR_db_admin_password="$(openssl rand -hex 16)"   # Azure
export TF_VAR_db_password="$(openssl rand -hex 16)"         # Google Cloud
```

Keep this terminal open: step 4 uses the same variable to build the connection string.

(PowerShell: `$env:TF_VAR_db_password = -join ((48..57) + (97..102) | Get-Random -Count 32 | % {[char]$_})`.)

**3. Plan, read, apply:**

```bash
terraform init -backend-config=backend.hcl
terraform plan -out=tfplan
terraform apply tfplan
```

Read the plan before you apply: it should only create, never destroy. The apply takes 20 to 40
minutes. Then point kubectl at the cluster with the command in `terraform output kubeconfig_command`.

**4. Put the two connection strings in the vault.** Terraform made the entries, not the values.

AWS (the RDS password is in the secret RDS manages):

```bash
PW=$(aws secretsmanager get-secret-value --secret-id "$(terraform output -raw postgres_password_secret)" --query SecretString --output text | python3 -c "import json,sys; print(json.load(sys.stdin)['password'])")
HOST=$(terraform output -raw postgres_endpoint)
aws secretsmanager put-secret-value --secret-id airline-ai-database-url --secret-string "postgresql://airline:$PW@$HOST/airline?sslmode=require"
REDIS=$(terraform output -json redis_endpoint | python3 -c "import json,sys; e=json.load(sys.stdin)[0]; print(f\"rediss://{e['address']}:{e['port']}/0\")")
aws secretsmanager put-secret-value --secret-id airline-ai-redis-url --secret-string "$REDIS"
```

Azure:

```bash
KV=$(terraform output -raw vault_name); RG=airline-ai-dev-rg
KEY=$(az redisenterprise database list-keys --cluster-name airline-ai-dev-redis -g $RG --query primaryKey -o tsv)
az keyvault secret set --vault-name $KV -n airline-ai-redis-url --value "rediss://:$KEY@$(terraform output -raw redis_host):10000/0"
az keyvault secret set --vault-name $KV -n airline-ai-database-url --value "postgresql://airline:$TF_VAR_db_admin_password@$(terraform output -raw postgres_host):5432/airline?sslmode=require"
```

Google Cloud (Memorystore uses its own CA for TLS, so the pods get that CA too):

```bash
AUTH=$(gcloud redis instances get-auth-string airline-ai-dev-redis --region me-central1 --format "value(authString)")
HOST=$(terraform output -json redis | python3 -c "import json,sys; r=json.load(sys.stdin); print(f\"{r['host']}:{r['port']}\")")
printf '%s' "rediss://:$AUTH@$HOST/0" | gcloud secrets versions add airline-ai-redis-url --data-file=-
gcloud redis instances describe airline-ai-dev-redis --region me-central1 --format "value(serverCaCerts[0].cert)" | gcloud secrets versions add airline-ai-redis-ca --data-file=-
printf '%s' "postgresql://airline:$TF_VAR_db_password@$(terraform output -raw postgres_private_ip):5432/airline?sslmode=require" | gcloud secrets versions add airline-ai-database-url --data-file=-
```

**5. Build the cloud image and push it** to the registry in `terraform output`:

```bash
docker build --build-arg CLOUD=1 -t <registry>/airline-ai/platform:v1 ../../app   # AWS and Azure
docker build --build-arg CLOUD=1 -t <registry>/platform:v1 ../../app               # Google Cloud
docker push <the tag you built>
```

Sign in to the registry first: `aws ecr get-login-password | docker login ...`, `az acr login -n ...`,
or `gcloud auth configure-docker me-central1-docker.pkg.dev`.

**6. Install External Secrets Operator** (it copies the vault's values into the cluster):

```bash
helm repo add external-secrets https://charts.external-secrets.io
helm install external-secrets external-secrets/external-secrets -n external-secrets --create-namespace --version 3.0.0
```

On Azure, also label its pods for workload identity: add `--set podLabels."azure\.workload\.identity/use"=true`.

**7. Fill in the overlay.** Every `REPLACE_` in `k8s/overlays/<cloud>/` gets a value from
`terraform output`; the image line gets the tag from step 5. Then check and apply:

```bash
cd ../../k8s/overlays/aws                       # or azure, gcp
grep -rn REPLACE_ .                             # nothing may be left
kustomize edit set image airline-ai=<the tag you pushed>
kubectl kustomize . | python ../../../tools/check_manifests.py -
kubectl apply -k .
```

**8. Wait, then run the smoke test in the cluster:**

```bash
kubectl -n airline-ai get externalsecret platform-secrets      # STATUS SecretSynced
kubectl -n airline-ai wait --for=condition=complete job/platform-init --timeout=15m
kubectl -n airline-ai rollout status deploy --timeout=10m
kubectl -n airline-ai create job smoke --from=cronjob/smoke-test
kubectl -n airline-ai wait --for=condition=complete job/smoke --timeout=10m && kubectl -n airline-ai logs job/smoke
```

Expected: `16 of 16 checks passed`, with the gateway now calling Claude: check 4 shows the Claude
model id, and the gateway's logs show `"provider": "bedrock"` (or `foundry`, `vertex`).

**9. Look at what you built** with the architect's eyes: the lake bucket's access logs, the model's
calls in the gateway logs (no raw text), the budget's current spend, and the pods' identities
(no keys anywhere: `kubectl -n airline-ai get secrets` shows only `platform-secrets`).

**10. Tear it all down the same day:**

```bash
kubectl delete -k .                 # from k8s/overlays/<cloud>
cd ../../../terraform/aws           # or azure, gcp
terraform destroy
```

Then open the cloud's billing page the next morning: the day's cost should stop growing. On Azure,
the Key Vault stays recoverable for 90 days (purge protection); on AWS, RDS takes no final snapshot
in `dev`.

## Check it worked

- [ ] The smoke test passed in the cloud, and the gateway used the cloud's Claude endpoint.
- [ ] No key or password is in Git, in Terraform state, or in a Kubernetes manifest.
- [ ] `terraform destroy` finished, and the budget shows no new spend the next day.

## If it fails

| What you see | What to do |
|---|---|
| `ExternalSecret` status `SecretSyncedError` | The vault entry has no value (step 4), or External Secrets has no identity: check its pod identity, federated credential or principal in `identity.tf` |
| Pods stuck `ContainerCreating` with a volume error | The bucket CSI driver: on AWS the Mountpoint add-on, on Azure `blob_driver_enabled`, on Google Cloud the FUSE add-on and the pod annotation. `kubectl describe pod` names the problem |
| Gateway logs `AccessDenied` or `403` from the model | Model access is not enabled (see "Before you start"), or the gateway's identity lacks the role |
| `redis.exceptions.ConnectionError ... certificate verify failed` | Google Cloud: the `airline-ai-redis-ca` secret is empty (step 4) |
| `terraform destroy` stops on a bucket or a registry | `prod` protects them on purpose; in `dev` they are deleted with their contents |

## What you learned

- The same files go from a laptop to a cloud: only the overlay and the Terraform root change.
- Workload identity replaces every key: each pod gets only the rights its work needs.
- The residency decision is made per store and per endpoint, and written down before go-live.
- Teardown is part of the lab: cloud costs are paid by the hour, not by the use.
