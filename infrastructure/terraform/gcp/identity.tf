# Each Kubernetes service account is its own IAM principal (Workload Identity Federation for GKE).
# No Google service account keys, no annotations.

# The services read the lake (models, schedule, fleet); only the ML jobs write it.
resource "google_storage_bucket_iam_member" "lake_read" {
  for_each = toset(["delay-service", "recovery-optimiser", "virtual-agent"])
  bucket   = google_storage_bucket.lake.name
  role     = "roles/storage.objectViewer"
  member   = local.principal[each.key]
}

resource "google_storage_bucket_iam_member" "lake_write" {
  bucket = google_storage_bucket.lake.name
  role   = "roles/storage.objectUser"
  member = local.principal["ml-jobs"]
}

# The gateway may call Claude on Vertex AI. Project-level, so it needs project IAM rights to apply.
resource "google_project_iam_member" "gateway_vertex" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = local.principal["llm-gateway"]
}

resource "google_secret_manager_secret_iam_member" "eso" {
  for_each  = google_secret_manager_secret.platform
  secret_id = each.value.id
  role      = "roles/secretmanager.secretAccessor"
  member    = local.principal["external-secrets"]
}
