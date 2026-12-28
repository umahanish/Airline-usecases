# Workload identity: each Kubernetes service account gets its own IAM role through EKS Pod Identity,
# with only the rights its work needs. No access keys exist anywhere.

data "aws_iam_policy_document" "pod_identity_trust" {
  statement {
    actions = ["sts:AssumeRole", "sts:TagSession"]
    principals {
      type        = "Service"
      identifiers = ["pods.eks.amazonaws.com"]
    }
  }
}

data "aws_iam_policy_document" "lake_read" {
  statement {
    actions   = ["s3:GetObject", "s3:ListBucket"]
    resources = [aws_s3_bucket.lake.arn, "${aws_s3_bucket.lake.arn}/*"]
  }
  statement {
    actions   = ["kms:Decrypt"]
    resources = [aws_kms_key.platform.arn]
  }
}

data "aws_iam_policy_document" "lake_write" {
  statement {
    actions   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket", "s3:AbortMultipartUpload"]
    resources = [aws_s3_bucket.lake.arn, "${aws_s3_bucket.lake.arn}/*"]
  }
  statement {
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [aws_kms_key.platform.arn]
  }
}

data "aws_iam_policy_document" "gateway" {
  statement {
    sid = "ClaudeOnBedrock"
    # bedrock-runtime (newer models with a geography prefix) and the Messages-API endpoint (Mantle).
    actions = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream", "bedrock-mantle:CreateInference"]
    # Scope this to the model and inference-profile ARNs you enabled, before production.
    resources = ["*"]
  }
}

data "aws_iam_policy_document" "external_secrets" {
  statement {
    actions   = ["secretsmanager:GetSecretValue", "secretsmanager:DescribeSecret"]
    resources = [for s in aws_secretsmanager_secret.platform : s.arn]
  }
  statement {
    actions   = ["kms:Decrypt"]
    resources = [aws_kms_key.platform.arn]
  }
}

locals {
  workloads = merge(
    { for w in local.lake_readers : w => { namespace = var.namespace, policy = data.aws_iam_policy_document.lake_read.json } },
    { for w in local.lake_writers : w => { namespace = var.namespace, policy = data.aws_iam_policy_document.lake_write.json } },
    {
      llm-gateway      = { namespace = var.namespace, policy = data.aws_iam_policy_document.gateway.json }
      external-secrets = { namespace = "external-secrets", policy = data.aws_iam_policy_document.external_secrets.json }
    },
  )
}

resource "aws_iam_role" "workload" {
  for_each           = local.workloads
  name               = "${local.prefix}-${each.key}"
  assume_role_policy = data.aws_iam_policy_document.pod_identity_trust.json
}

resource "aws_iam_role_policy" "workload" {
  for_each = local.workloads
  name     = "workload"
  role     = aws_iam_role.workload[each.key].id
  policy   = each.value.policy
}

resource "aws_eks_pod_identity_association" "workload" {
  for_each        = local.workloads
  cluster_name    = module.eks.cluster_name
  namespace       = each.value.namespace
  service_account = each.key
  role_arn        = aws_iam_role.workload[each.key].arn
}
