# Pipelines: infrastructure as code, MLOps and the application

Three GitHub Actions pipelines that meet in Git. They live here, not in `.github/workflows/`, so they
do not run until you copy them into your fork and set its variables (lab 8).

| Pipeline | Runs on | What it does | Who approves |
|---|---|---|---|
| [`iac.yml`](iac.yml) | Changes to `infrastructure/terraform/` | fmt, validate, plan on the pull request; refuses a plan that deletes a data store; apply on merge | A person, in the `cloud-apply` environment |
| [`mlops.yml`](mlops.yml) | Model code changes; weekly; on demand after a drift alert | Trains on synthetic data in CI and runs the gate and a drift test; then trains in the cluster on the real lake | The gate; plus a named approver for Tier 1 and 2 models |
| [`app-deploy.yml`](app-deploy.yml) | Changes to `infrastructure/app/` or `k8s/` | Unit tests, one image, a vulnerability scan, push, pin by digest, deploy to dev, smoke test in the cluster, then the same digest to prod | A person, in the `prod` environment |

GitHub signs in to each cloud with OIDC: there are no cloud keys in the repository. The variables
each pipeline reads (`CLOUD`, `PLAN_ROLE_ARN`, `WIF_PROVIDER`, `IMAGE_REPOSITORY` and the others) are
repository or environment variables, not secrets, except the database password.

The repo's own check, [`.github/workflows/infrastructure-checks.yml`](../../.github/workflows/infrastructure-checks.yml),
is active: it runs the unit tests, the Compose smoke test, `terraform validate` on the three roots
and the manifest checks on every pull request, with no cloud account.
