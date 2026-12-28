# The network: nodes, the database and the cache live in private subnets; only load balancers
# sit in public ones. Flow logs record who talked to whom.
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 6.0"

  name = local.prefix
  cidr = var.vpc_cidr
  azs  = local.azs

  private_subnets  = [for i in range(3) : cidrsubnet(var.vpc_cidr, 4, i)]
  public_subnets   = [for i in range(3) : cidrsubnet(var.vpc_cidr, 8, 48 + i)]
  intra_subnets    = [for i in range(3) : cidrsubnet(var.vpc_cidr, 8, 52 + i)] # control plane, no internet
  database_subnets = [for i in range(3) : cidrsubnet(var.vpc_cidr, 8, 56 + i)] # RDS and ElastiCache

  create_database_subnet_group = true
  enable_nat_gateway           = true
  single_nat_gateway           = !local.prod # dev: one NAT to save money; prod: one per zone

  enable_flow_log                                 = true
  create_flow_log_cloudwatch_log_group            = true
  create_flow_log_cloudwatch_iam_role             = true
  flow_log_cloudwatch_log_group_retention_in_days = 30
  vpc_flow_log_iam_role_name                      = "${local.prefix}-vpc-flow-log"
  vpc_flow_log_iam_policy_name                    = "${local.prefix}-vpc-flow-log"

  public_subnet_tags  = { "kubernetes.io/role/elb" = 1 }
  private_subnet_tags = { "kubernetes.io/role/internal-elb" = 1 }
}

# The database and the cache accept connections from the cluster's nodes and pods only.
resource "aws_security_group" "data" {
  name        = "${local.prefix}-data"
  description = "PostgreSQL and Redis, reachable from the EKS cluster only"
  vpc_id      = module.vpc.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "postgres" {
  security_group_id            = aws_security_group.data.id
  referenced_security_group_id = module.eks.cluster_primary_security_group_id
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
  description                  = "PostgreSQL from EKS"
}

resource "aws_vpc_security_group_ingress_rule" "redis" {
  security_group_id            = aws_security_group.data.id
  referenced_security_group_id = module.eks.cluster_primary_security_group_id
  ip_protocol                  = "tcp"
  from_port                    = 6379
  to_port                      = 6380
  description                  = "ElastiCache from EKS"
}
