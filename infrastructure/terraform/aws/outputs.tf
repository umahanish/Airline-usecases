output "kubeconfig_command" {
  description = "Run this to point kubectl at the cluster."
  value       = "aws eks update-kubeconfig --region ${var.region} --name ${module.eks.cluster_name}"
}

output "image_repository" {
  value = aws_ecr_repository.platform.repository_url
}

output "lake_bucket" {
  description = "REPLACE_LAKE_BUCKET in k8s/overlays/aws/lake-volume.yaml."
  value       = aws_s3_bucket.lake.bucket
}

output "postgres_endpoint" {
  description = "Host and port for DATABASE_URL. The password is in the secret below (RDS manages it)."
  value       = aws_db_instance.postgres.endpoint
}

output "postgres_password_secret" {
  value = aws_db_instance.postgres.master_user_secret[0].secret_arn
}

output "redis_endpoint" {
  description = "For REDIS_URL: rediss://<address>:<port>/0 (TLS)."
  value       = aws_elasticache_serverless_cache.redis.endpoint
}

output "secrets_to_set" {
  description = "Set these two values once from your terminal (lab 8, step 4)."
  value       = [for s in aws_secretsmanager_secret.platform : s.name]
}
