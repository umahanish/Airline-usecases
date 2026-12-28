# One key ring, one key: etcd secrets, images, the lake and the database.
resource "google_kms_key_ring" "main" {
  name       = local.prefix
  location   = var.region
  depends_on = [google_project_service.apis]
}

resource "google_kms_crypto_key" "platform" {
  name            = "platform"
  key_ring        = google_kms_key_ring.main.id
  rotation_period = "7776000s" # 90 days
}

data "google_storage_project_service_account" "gcs" {}

locals {
  kms_users = {
    gke = "serviceAccount:service-${data.google_project.current.number}@container-engine-robot.iam.gserviceaccount.com"
    ar  = "serviceAccount:service-${data.google_project.current.number}@gcp-sa-artifactregistry.iam.gserviceaccount.com"
    gcs = "serviceAccount:${data.google_storage_project_service_account.gcs.email_address}"
    # Cloud SQL's service agent exists once the API has been used; if this grant fails on the first
    # apply, run: gcloud beta services identity create --service=sqladmin.googleapis.com
    sql = "serviceAccount:service-${data.google_project.current.number}@gcp-sa-cloud-sql.iam.gserviceaccount.com"
  }
}

resource "google_kms_crypto_key_iam_member" "service_agents" {
  for_each      = local.kms_users
  crypto_key_id = google_kms_crypto_key.platform.id
  role          = "roles/cloudkms.cryptoKeyEncrypterDecrypter"
  member        = each.value
  depends_on    = [google_project_service.apis]
}
