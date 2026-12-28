data "aws_availability_zones" "available" {
  state = "available"
}

data "aws_caller_identity" "current" {}

locals {
  prefix = "${var.name}-${var.environment}"
  prod   = var.environment == "prod"
  azs    = slice(data.aws_availability_zones.available.names, 0, 3)

  tags = {
    project     = var.name
    environment = var.environment
    owner       = var.owner
    managed_by  = "terraform"
    module      = "airline-ai-platform"
  }

  # Which platform workloads may read or write the lake bucket (identity.tf).
  lake_readers = ["delay-service", "recovery-optimiser", "virtual-agent"]
  lake_writers = ["ml-jobs"]
}
