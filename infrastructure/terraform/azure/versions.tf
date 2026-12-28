terraform {
  # 1.11 or newer: write-only arguments keep the database password out of state.
  required_version = ">= 1.11"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 5.0"
    }
  }

  # Partial backend: values come from `terraform init -backend-config=backend.hcl` (see the example).
  backend "azurerm" {}
}
