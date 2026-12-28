# The Kubernetes cluster. EKS Auto Mode runs the nodes, networking, storage, load balancers and
# Pod Identity for you. No GPU pool: the models here are small CPU models, and the LLM is called
# through Bedrock (architecture.md, ADR-02).
module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 21.0"

  name               = local.prefix
  kubernetes_version = var.kubernetes_version

  endpoint_private_access      = true
  endpoint_public_access       = length(var.api_public_cidrs) > 0
  endpoint_public_access_cidrs = var.api_public_cidrs

  enable_cluster_creator_admin_permissions = false
  access_entries = {
    for i, arn in var.cluster_admin_arns : "admin-${i}" => {
      principal_arn = arn
      policy_associations = {
        admin = {
          policy_arn   = "arn:aws:eks::aws:cluster-access-policy/AmazonEKSClusterAdminPolicy"
          access_scope = { type = "cluster" }
        }
      }
    }
  }

  compute_config = {
    enabled    = true
    node_pools = ["system", "general-purpose"]
  }

  vpc_id                   = module.vpc.vpc_id
  subnet_ids               = module.vpc.private_subnets
  control_plane_subnet_ids = module.vpc.intra_subnets

  enabled_log_types = ["api", "audit", "authenticator"]
  encryption_config = {
    resources = ["secrets"]
  }

  # The lake bucket is mounted into pods with Mountpoint for Amazon S3 (k8s/overlays/aws/lake-volume.yaml).
  addons = {
    aws-mountpoint-s3-csi-driver = {
      most_recent = true
    }
  }
}
