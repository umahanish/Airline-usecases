# The operational stores, on private addresses only: Memorystore for Redis (stream, online features,
# gateway budgets and cache) and Cloud SQL for PostgreSQL (claims, approvals, forecasts, audit).

resource "google_redis_instance" "main" {
  name                    = "${local.prefix}-redis"
  region                  = var.region
  tier                    = local.prod ? "STANDARD_HA" : "BASIC"
  memory_size_gb          = local.prod ? 5 : 1
  redis_version           = "REDIS_7_2"
  authorized_network      = google_compute_network.main.id
  connect_mode            = "PRIVATE_SERVICE_ACCESS"
  auth_enabled            = true                    # the AUTH string goes into REDIS_URL
  transit_encryption_mode = "SERVER_AUTHENTICATION" # TLS on port 6378
  customer_managed_key    = google_kms_crypto_key.platform.id
  depends_on              = [google_service_networking_connection.private_services, google_kms_crypto_key_iam_member.service_agents]
}

resource "google_sql_database_instance" "postgres" {
  name                = "${local.prefix}-postgres"
  region              = var.region
  database_version    = var.postgres_version
  encryption_key_name = google_kms_crypto_key.platform.id
  deletion_protection = local.prod

  settings {
    tier              = local.prod ? "db-custom-2-7680" : "db-g1-small"
    edition           = "ENTERPRISE"
    availability_type = local.prod ? "REGIONAL" : "ZONAL"
    disk_autoresize   = true

    ip_configuration {
      ipv4_enabled                                  = false
      private_network                               = google_compute_network.main.id
      enable_private_path_for_google_cloud_services = true
      ssl_mode                                      = "ENCRYPTED_ONLY"
    }

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = local.prod
    }

    database_flags {
      name  = "cloudsql.iam_authentication"
      value = "on"
    }

    database_flags {
      name  = "log_connections"
      value = "on"
    }

    database_flags {
      name  = "log_disconnections"
      value = "on"
    }

    database_flags {
      name  = "log_checkpoints"
      value = "on"
    }

    database_flags {
      name  = "log_lock_waits"
      value = "on"
    }
  }

  depends_on = [google_service_networking_connection.private_services, google_kms_crypto_key_iam_member.service_agents]
}

resource "google_sql_database" "airline" {
  name     = "airline"
  instance = google_sql_database_instance.postgres.name
}

resource "google_sql_user" "airline" {
  name                = "airline"
  instance            = google_sql_database_instance.postgres.name
  password_wo         = var.db_password # write-only: never stored in state
  password_wo_version = var.db_password_version
}
