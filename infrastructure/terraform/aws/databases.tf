# The operational stores: RDS PostgreSQL (claims, approvals, forecasts, audit) and ElastiCache
# (the event stream, online features, gateway budgets and cache).

resource "aws_db_parameter_group" "postgres" {
  name   = "${local.prefix}-postgres${var.postgres_version}"
  family = "postgres${var.postgres_version}"

  parameter {
    name  = "rds.force_ssl"
    value = "1" # TLS only
  }
  parameter {
    name  = "log_connections"
    value = "1"
  }
}

resource "aws_db_instance" "postgres" {
  identifier     = "${local.prefix}-postgres"
  engine         = "postgres"
  engine_version = var.postgres_version
  instance_class = var.db_instance_class
  db_name        = "airline"
  username       = "airline"

  # RDS makes the password and keeps it in Secrets Manager, rotated, never in Terraform state.
  manage_master_user_password   = true
  master_user_secret_kms_key_id = aws_kms_key.platform.arn

  allocated_storage     = 20
  max_allocated_storage = 200
  storage_type          = "gp3"
  storage_encrypted     = true
  kms_key_id            = aws_kms_key.platform.arn

  db_subnet_group_name   = module.vpc.database_subnet_group_name
  vpc_security_group_ids = [aws_security_group.data.id]
  publicly_accessible    = false
  multi_az               = local.prod
  parameter_group_name   = aws_db_parameter_group.postgres.name

  iam_database_authentication_enabled = true
  backup_retention_period             = local.prod ? 14 : 1
  deletion_protection                 = local.prod
  skip_final_snapshot                 = !local.prod
  final_snapshot_identifier           = local.prod ? "${local.prefix}-postgres-final" : null
  copy_tags_to_snapshot               = true
  auto_minor_version_upgrade          = true
  enabled_cloudwatch_logs_exports     = ["postgresql"]
  performance_insights_enabled        = true
  performance_insights_kms_key_id     = aws_kms_key.platform.arn
}

# ElastiCache Serverless for Valkey: Redis-compatible, streams included, TLS always on.
# It accepts any client the security group lets in. Before production, add a user group with
# IAM authentication or passwords (architecture.md, production gaps).
resource "aws_elasticache_serverless_cache" "redis" {
  name                 = "${local.prefix}-redis"
  engine               = "valkey"
  major_engine_version = "8"
  kms_key_id           = aws_kms_key.platform.arn
  security_group_ids   = [aws_security_group.data.id]
  subnet_ids           = module.vpc.database_subnets

  cache_usage_limits {
    data_storage {
      maximum = local.prod ? 50 : 2
      unit    = "GB"
    }
    ecpu_per_second {
      maximum = local.prod ? 50000 : 5000
    }
  }

  daily_snapshot_time      = "01:00"
  snapshot_retention_limit = local.prod ? 7 : 1
}
