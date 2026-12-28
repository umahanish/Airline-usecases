variable "region" {
  description = "AWS region. AWS has no Qatar region: me-central-1 (UAE) is the nearest. Record the choice in an ADR (residency.md)."
  type        = string
  default     = "me-central-1"
}

variable "environment" {
  description = "dev, staging or prod. Changes sizes and safety switches."
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging or prod."
  }
}

variable "name" {
  description = "Short name used as a prefix for every resource."
  type        = string
  default     = "airline-ai"
}

variable "owner" {
  description = "Who to ask about these resources (a tag)."
  type        = string
}

variable "kubernetes_version" {
  description = "EKS minor version. Check the EKS version calendar before you change it."
  type        = string
  default     = "1.35"
}

variable "vpc_cidr" {
  type    = string
  default = "10.50.0.0/16"
}

variable "api_public_cidrs" {
  description = "CIDRs allowed to reach the public Kubernetes API endpoint. Empty = private endpoint only."
  type        = list(string)
  default     = []
}

variable "cluster_admin_arns" {
  description = "IAM principal ARNs that get cluster-admin through EKS access entries."
  type        = list(string)
  default     = []
}

variable "postgres_version" {
  description = "RDS PostgreSQL major version. Check `aws rds describe-db-engine-versions --engine postgres` in your region."
  type        = string
  default     = "18"
}

variable "db_instance_class" {
  type    = string
  default = "db.t4g.small"
}

variable "monthly_budget_usd" {
  description = "Monthly budget. Alerts at 50%, 80% and 100% of actual spend, and at 100% forecast."
  type        = number
  default     = 200
}

variable "budget_email" {
  description = "Where budget alerts go."
  type        = string
}

variable "namespace" {
  description = "Kubernetes namespace of the platform (k8s/base/kustomization.yaml)."
  type        = string
  default     = "airline-ai"
}
