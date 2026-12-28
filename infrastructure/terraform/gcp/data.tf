# The image registry, the lake bucket with its access logs, and the secret entries.
resource "google_artifact_registry_repository" "images" {
  repository_id = var.name
  location      = var.region
  format        = "DOCKER"
  kms_key_name  = google_kms_crypto_key.platform.id

  docker_config {
    immutable_tags = true
  }

  depends_on = [google_kms_crypto_key_iam_member.service_agents]
}

resource "google_artifact_registry_repository_iam_member" "nodes_pull" {
  repository = google_artifact_registry_repository.images.name
  location   = var.region
  role       = "roles/artifactregistry.reader"
  member     = "serviceAccount:${google_service_account.nodes.email}"
}

resource "google_storage_bucket" "access_logs" {
  name                        = "${local.prefix}-access-logs-${var.project_id}"
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = !local.prod

  # This bucket receives the access logs of the others; it does not log to itself.
  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 365
    }
    action {
      type = "Delete"
    }
  }

  lifecycle_rule {
    condition {
      days_since_noncurrent_time = 30
    }
    action {
      type = "Delete"
    }
  }
}

resource "google_storage_bucket_iam_member" "access_logs_writer" {
  bucket = google_storage_bucket.access_logs.name
  role   = "roles/storage.objectCreator"
  member = "group:cloud-storage-analytics@google.com" # Google's log delivery writes the usage logs
}

resource "google_storage_bucket" "lake" {
  name                        = "${local.prefix}-lake-${var.project_id}"
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = !local.prod

  versioning {
    enabled = true
  }

  encryption {
    default_kms_key_name = google_kms_crypto_key.platform.id
  }

  lifecycle_rule {
    condition {
      days_since_noncurrent_time = 90
    }
    action {
      type = "Delete"
    }
  }

  logging {
    log_bucket        = google_storage_bucket.access_logs.name
    log_object_prefix = "lake"
  }

  depends_on = [google_kms_crypto_key_iam_member.service_agents]
}

# DATABASE_URL and REDIS_URL. Terraform makes the entries; add the values from your terminal
# (lab 8, step 4), so they never land in Git or Terraform state:
#   printf '%s' 'postgresql://...' | gcloud secrets versions add airline-ai-database-url --data-file=-
resource "google_secret_manager_secret" "platform" {
  # redis-ca: Memorystore's server CA certificate, so pods verify the TLS connection (lab 8, step 4).
  for_each  = toset(["airline-ai-database-url", "airline-ai-redis-url", "airline-ai-redis-ca"])
  secret_id = each.key
  replication {
    user_managed {
      replicas {
        location = var.region # stays in the region you chose for residency
      }
    }
  }
  depends_on = [google_project_service.apis]
}
