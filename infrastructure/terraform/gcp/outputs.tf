output "kubeconfig_command" {
  value = "gcloud container clusters get-credentials ${google_container_cluster.main.name} --region ${var.region} --project ${var.project_id}"
}

output "image_repository" {
  value = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.images.repository_id}"
}

output "lake_bucket" {
  description = "REPLACE_LAKE_BUCKET in k8s/overlays/gcp/lake-volume.yaml."
  value       = google_storage_bucket.lake.name
}

output "postgres_private_ip" {
  value = google_sql_database_instance.postgres.private_ip_address
}

output "redis" {
  description = "For REDIS_URL: rediss://:<auth string>@<host>:<port>/0. Get the AUTH string with gcloud redis instances get-auth-string."
  value       = { host = google_redis_instance.main.host, port = google_redis_instance.main.port }
}

output "secrets_to_set" {
  value = [for s in google_secret_manager_secret.platform : s.secret_id]
}
