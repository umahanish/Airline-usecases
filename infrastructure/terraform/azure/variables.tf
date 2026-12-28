variable "subscription_id" {
  type = string
}

variable "location" {
  description = "Azure region. Qatar Central keeps data in Qatar; check each service is offered there (residency.md)."
  type        = string
  default     = "qatarcentral"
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

variable "kubernetes_version" {
  description = "AKS minor version. Check `az aks get-versions --location <region>`."
  type        = string
  default     = "1.35"
}

variable "vnet_cidr" {
  type    = string
  default = "10.70.0.0/16"
}

variable "api_authorized_cidrs" {
  description = "CIDRs that may reach the AKS API server. Empty = private cluster."
  type        = list(string)
  default     = []
}

variable "admin_group_object_ids" {
  description = "Entra ID groups whose members are cluster admins."
  type        = list(string)
  default     = []
}

variable "system_vm_size" {
  type    = string
  default = "Standard_D4ds_v5"
}

variable "cpu_vm_size" {
  type    = string
  default = "Standard_D4ds_v5"
}

variable "postgres_version" {
  description = "PostgreSQL Flexible Server major version offered in your region."
  type        = string
  default     = "17"
}

variable "db_admin_password" {
  description = "PostgreSQL admin password. Pass it with TF_VAR_db_admin_password; it is write-only and never stored in state."
  type        = string
  sensitive   = true
  ephemeral   = true
}

variable "db_admin_password_version" {
  description = "Bump this number when you change db_admin_password, so Terraform sends the new one."
  type        = number
  default     = 1
}

variable "foundry_account_id" {
  description = "Resource id of the Foundry (AI Services) account with your Claude deployments. Empty = no role assignment."
  type        = string
  default     = ""
}

variable "monthly_budget_usd" {
  type    = number
  default = 200
}

variable "budget_email" {
  type = string
}

variable "budget_start_date" {
  description = "First day of the budget, in RFC 3339, the first of a month (for example 2027-01-01T00:00:00Z)."
  type        = string
}

variable "namespace" {
  type    = string
  default = "airline-ai"
}
