variable "name_prefix" { type = string }
variable "suffix" { type = string }
variable "lab_mode" { type = string }
variable "schedule_expression" { type = string }
variable "evidence_bucket_name" { type = string }
variable "evidence_bucket_arn" { type = string }
variable "agent_log_group_name" { type = string }
variable "findings_table_name" { type = string }
variable "findings_table_arn" { type = string }
variable "control_baselines_param" { type = string }
variable "trail_name" { type = string }
variable "gateway_function_name" { type = string }
variable "gateway_role_name" { type = string }
variable "runtime_role_name" { type = string }
variable "lambda_role_arn" { type = string }
variable "alert_topic_arn" { type = string }
variable "enable_cloudtrail" { type = bool }

data "archive_file" "ccm" {
  type        = "zip"
  source_file = "${path.root}/lambda/ccm_evaluator/handler.py"
  output_path = "${path.module}/ccm.zip"
}

resource "aws_lambda_function" "ccm" {
  function_name    = "${var.name_prefix}-ccm-${var.suffix}"
  role             = var.lambda_role_arn
  handler          = "handler.handler"
  runtime          = "python3.12"
  filename         = data.archive_file.ccm.output_path
  source_code_hash = data.archive_file.ccm.output_base64sha256
  timeout          = 60
  memory_size      = 128

  environment {
    variables = {
      EVIDENCE_BUCKET   = var.evidence_bucket_name
      AGENT_LOG_GROUP   = var.agent_log_group_name
      FINDINGS_TABLE    = var.findings_table_name
      BASELINES_PARAM   = var.control_baselines_param
      TRAIL_NAME        = var.trail_name
      GATEWAY_ROLE_NAME = var.gateway_role_name
      RUNTIME_ROLE_NAME = var.runtime_role_name
      ENABLE_CLOUDTRAIL = tostring(var.enable_cloudtrail)
      ALERT_TOPIC_ARN   = var.alert_topic_arn
      LAB_MODE          = var.lab_mode
    }
  }
}

resource "aws_cloudwatch_event_rule" "ccm" {
  name                = "${var.name_prefix}-ccm-${var.suffix}"
  schedule_expression = var.schedule_expression
}

resource "aws_cloudwatch_event_target" "ccm" {
  rule      = aws_cloudwatch_event_rule.ccm.name
  target_id = "ccm"
  arn       = aws_lambda_function.ccm.arn
}

resource "aws_lambda_permission" "events" {
  statement_id  = "AllowExecutionFromEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.ccm.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.ccm.arn
}

output "function_name" { value = aws_lambda_function.ccm.function_name }
output "function_arn" { value = aws_lambda_function.ccm.arn }
