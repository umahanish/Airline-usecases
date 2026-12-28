variable "project_id" {
  type = string
}

variable "region" {
  description = "me-central1 is Doha. Check each service is offered there (residency.md)."
  type        = string
  default     = "me-central1"
}

variable "environment" {
  type    = string
  default = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging or prod."
  }
}

variable "name" {
  type    = string
  default = "airline-ai"
}

variable "owner" {
  type = string
}

variable "subnet_cidr" {
  type    = string
  default = "10.80.0.0/20"
}

variable "pods_cidr" {
  type    = string
  default = "10.84.0.0/14"
}

variable "services_cidr" {
  type    = string
  default = "10.88.0.0/20"
}

variable "api_authorized_cidrs" {
  description = "CIDRs that may reach the control plane. Empty = private endpoint only."
  type        = list(string)
  default     = []
}

variable "cpu_machine_type" {
  type    = string
  default = "e2-standard-4"
}

variable "postgres_version" {
  description = "Cloud SQL version, for example POSTGRES_17. Check `gcloud sql tiers list` and the release notes."
  type        = string
  default     = "POSTGRES_17"
}

variable "db_password" {
  description = "Password for the database user airline. Pass it with TF_VAR_db_password; write-only, never in state."
  type        = string
  sensitive   = true
  ephemeral   = true
}

variable "db_password_version" {
  description = "Bump this number when you change db_password."
  type        = number
  default     = 1
}

variable "billing_account" {
  description = "Billing account id for the budget. Empty = no budget resource (create one in the console)."
  type        = string
  default     = ""
}

variable "monthly_budget_usd" {
  type    = number
  default = 200
}

variable "namespace" {
  type    = string
  default = "airline-ai"
}
