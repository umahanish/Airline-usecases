terraform {
  # 1.11 or newer: write-only arguments keep the database password out of state.
  required_version = ">= 1.11"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }

  # Partial backend: the state bucket comes from `terraform init -backend-config=backend.hcl`.
  # Make the bucket once with the blueprint's bootstrap root (see ../README.md).
  backend "s3" {}
}
