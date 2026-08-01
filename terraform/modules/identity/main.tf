# IAM identities — least privilege vs broken overprivilege for CCM detection.
variable "name_prefix" { type = string }
variable "suffix" { type = string }
variable "is_compliant" { type = bool }
variable "evidence_bucket_arn" { type = string }
variable "operator_principal_arn" { type = string }

data "aws_caller_identity" "current" {}
data "aws_partition" "current" {}
data "aws_region" "current" {}

# Shared assume-role for Lambda services
data "aws_iam_policy_document" "lambda_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "gateway" {
  name               = "${var.name_prefix}-gateway-${var.suffix}"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

resource "aws_iam_role" "ccm" {
  name               = "${var.name_prefix}-ccm-${var.suffix}"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

# Intentionally overprivileged in broken mode so CTRL-AWS-IAM-LEASTPRIV-001 fails.
resource "aws_iam_role" "runtime" {
  name               = "${var.name_prefix}-runtime-${var.suffix}"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

resource "aws_iam_role_policy_attachment" "runtime_admin" {
  count      = var.is_compliant ? 0 : 1
  role       = aws_iam_role.runtime.name
  policy_arn = "arn:${data.aws_partition.current.partition}:iam::aws:policy/AdministratorAccess"
}

resource "aws_iam_role_policy" "runtime_scoped" {
  count = var.is_compliant ? 1 : 0
  name  = "runtime-scoped"
  role  = aws_iam_role.runtime.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:ListBucket"
        ]
        Resource = [
          var.evidence_bucket_arn,
          "${var.evidence_bucket_arn}/*"
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "gateway" {
  name = "gateway"
  role = aws_iam_role.gateway.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:DescribeLogStreams"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "s3:PutObject",
          "s3:GetObject"
        ]
        Resource = "${var.evidence_bucket_arn}/agent-invocations/*"
      }
    ]
  })
}

resource "aws_iam_role_policy" "ccm" {
  name = "ccm"
  role = aws_iam_role.ccm.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:FilterLogEvents",
          "logs:DescribeLogGroups"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetBucketPublicAccessBlock",
          "s3:GetEncryptionConfiguration",
          "s3:GetBucketVersioning",
          "s3:ListBucket",
          "s3:GetObject",
          "s3:PutObject"
        ]
        Resource = [
          var.evidence_bucket_arn,
          "${var.evidence_bucket_arn}/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:Query",
          "dynamodb:Scan"
        ]
        Resource = "arn:${data.aws_partition.current.partition}:dynamodb:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:table/${var.name_prefix}-findings-${var.suffix}"
      },
      {
        Effect = "Allow"
        Action = [
          "ssm:GetParameter"
        ]
        Resource = "arn:${data.aws_partition.current.partition}:ssm:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:parameter/ai-grc-lab/*"
      },
      {
        Effect = "Allow"
        Action = [
          "cloudtrail:GetTrailStatus",
          "cloudtrail:DescribeTrails",
          "iam:ListAttachedRolePolicies",
          "iam:ListRolePolicies",
          "iam:GetRole",
          "lambda:GetFunction",
          "sns:Publish"
        ]
        Resource = "*"
      }
    ]
  })
}

resource "aws_iam_role" "operator" {
  count = var.operator_principal_arn == "" ? 0 : 1
  name  = "${var.name_prefix}-operator-${var.suffix}"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { AWS = var.operator_principal_arn }
    }]
  })
}

resource "aws_iam_role_policy" "operator" {
  count = var.operator_principal_arn == "" ? 0 : 1
  name  = "operator-lab"
  role  = aws_iam_role.operator[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:ListBucket",
          "s3:GetObject",
          "s3:PutObject",
          "dynamodb:Scan",
          "dynamodb:Query",
          "logs:FilterLogEvents",
          "lambda:InvokeFunction",
          "ssm:GetParameter"
        ]
        Resource = "*"
      }
    ]
  })
}

output "gateway_role_arn" { value = aws_iam_role.gateway.arn }
output "gateway_role_name" { value = aws_iam_role.gateway.name }
output "ccm_role_arn" { value = aws_iam_role.ccm.arn }
output "runtime_role_name" { value = aws_iam_role.runtime.name }
output "operator_role_arn" { value = try(aws_iam_role.operator[0].arn, "") }
