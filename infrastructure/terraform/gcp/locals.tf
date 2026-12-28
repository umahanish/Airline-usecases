data "google_project" "current" {
  project_id = var.project_id
}

locals {
  prefix = "${var.name}-${var.environment}"
  prod   = var.environment == "prod"

  labels = {
    project     = var.name
    environment = var.environment
    owner       = var.owner
    managed_by  = "terraform"
    module      = "airline-ai-platform"
  }

  # Workload Identity Federation for GKE: a Kubernetes service account is an IAM principal by itself.
  wi_pool = "${var.project_id}.svc.id.goog"
  principal = {
    for sa in ["delay-service", "recovery-optimiser", "virtual-agent", "llm-gateway", "ml-jobs", "external-secrets"] :
    sa => "principal://iam.googleapis.com/projects/${data.google_project.current.number}/locations/global/workloadIdentityPools/${local.wi_pool}/subject/ns/${sa == "external-secrets" ? "external-secrets" : var.namespace}/sa/${sa}"
  }

  services = [
    "container.googleapis.com",
    "artifactregistry.googleapis.com",
    "cloudkms.googleapis.com",
    "secretmanager.googleapis.com",
    "aiplatform.googleapis.com",
    "redis.googleapis.com",
    "sqladmin.googleapis.com",
    "servicenetworking.googleapis.com",
    "billingbudgets.googleapis.com",
  ]
}

resource "google_project_service" "apis" {
  for_each           = toset(local.services)
  service            = each.value
  disable_on_destroy = false
}
