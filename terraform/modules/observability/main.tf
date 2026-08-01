# Observability: agent log group, findings table, baselines param, optional CloudTrail.
variable "name_prefix" { type = string }
variable "suffix" { type = string }
variable "log_retention_days" { type = number }
variable "enable_cloudtrail" { type = bool }
variable "evidence_bucket_id" { type = string }
variable "evidence_bucket_arn" { type = string }
variable "control_baselines" { type = any }

resource "aws_cloudwatch_log_group" "agent" {
  name              = "/ai-grc-lab/${var.name_prefix}/agent-traces-${var.suffix}"
  retention_in_days = var.log_retention_days
}

resource "aws_dynamodb_table" "findings" {
  name         = "${var.name_prefix}-findings-${var.suffix}"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "pk"
  range_key    = "sk"

  attribute {
    name = "pk"
    type = "S"
  }
  attribute {
    name = "sk"
    type = "S"
  }

  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }
}

resource "aws_ssm_parameter" "baselines" {
  name = "/ai-grc-lab/${var.name_prefix}/control-baselines-${var.suffix}"
  type = "String"
  value = jsonencode({
    version  = 1
    controls = var.control_baselines
  })
  overwrite = true
}

# CloudTrail management events — first copy free in-region.
data "aws_caller_identity" "current" {}
data "aws_partition" "current" {}

resource "aws_s3_bucket_policy" "trail" {
  count  = var.enable_cloudtrail ? 1 : 0
  bucket = var.evidence_bucket_id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "AWSCloudTrailAclCheck"
        Effect    = "Allow"
        Principal = { Service = "cloudtrail.amazonaws.com" }
        Action    = "s3:GetBucketAcl"
        Resource  = var.evidence_bucket_arn
      },
      {
        Sid       = "AWSCloudTrailWrite"
        Effect    = "Allow"
        Principal = { Service = "cloudtrail.amazonaws.com" }
        Action    = "s3:PutObject"
        Resource  = "${var.evidence_bucket_arn}/cloudtrail/AWSLogs/${data.aws_caller_identity.current.account_id}/*"
        Condition = {
          StringEquals = {
            "s3:x-amz-acl" = "bucket-owner-full-control"
          }
        }
      }
    ]
  })
}

resource "aws_cloudtrail" "lab" {
  count                         = var.enable_cloudtrail ? 1 : 0
  name                          = "${var.name_prefix}-trail-${var.suffix}"
  s3_bucket_name                = var.evidence_bucket_id
  s3_key_prefix                 = "cloudtrail"
  include_global_service_events = true
  is_multi_region_trail         = false
  enable_log_file_validation    = true

  event_selector {
    read_write_type           = "All"
    include_management_events = true
  }

  depends_on = [aws_s3_bucket_policy.trail]
}

output "agent_log_group_name" { value = aws_cloudwatch_log_group.agent.name }
output "agent_log_group_arn" { value = aws_cloudwatch_log_group.agent.arn }
output "findings_table_name" { value = aws_dynamodb_table.findings.name }
output "findings_table_arn" { value = aws_dynamodb_table.findings.arn }
output "control_baselines_param_name" { value = aws_ssm_parameter.baselines.name }
output "trail_name" { value = try(aws_cloudtrail.lab[0].name, "") }
