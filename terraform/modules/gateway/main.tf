variable "name_prefix" { type = string }
variable "suffix" { type = string }
variable "is_compliant" { type = bool }
variable "agent_log_group_name" { type = string }
variable "agent_log_group_arn" { type = string }
variable "evidence_bucket_name" { type = string }
variable "evidence_bucket_arn" { type = string }
variable "lambda_role_arn" { type = string }

data "archive_file" "gateway" {
  type        = "zip"
  output_path = "${path.module}/gateway.zip"
  source {
    content  = file("${path.root}/lambda/gateway/handler.py")
    filename = "handler.py"
  }
  source {
    content  = file("${path.root}/lambda/gateway/meridian_hooks.py")
    filename = "meridian_hooks.py"
  }
}

resource "aws_lambda_function" "gateway" {
  function_name    = "${var.name_prefix}-gateway-${var.suffix}"
  role             = var.lambda_role_arn
  handler          = "handler.handler"
  runtime          = "python3.12"
  filename         = data.archive_file.gateway.output_path
  source_code_hash = data.archive_file.gateway.output_base64sha256
  timeout          = 30
  memory_size      = 128 # cheapest practical

  environment {
    variables = {
      AGENT_LOG_GROUP = var.agent_log_group_name
      EVIDENCE_BUCKET = var.evidence_bucket_name
      LAB_MODE        = var.is_compliant ? "compliant" : "broken"
      MERIDIAN_GOVERN = "1"
    }
  }
}

resource "aws_lambda_function_url" "gateway" {
  function_name      = aws_lambda_function.gateway.function_name
  authorization_type = "NONE" # lab only — destroy after use; do not expose long-lived
  cors {
    allow_origins = ["*"]
    allow_methods = ["POST"]
  }
}

resource "aws_lambda_permission" "url" {
  statement_id           = "FunctionURLAllowPublicAccess"
  action                 = "lambda:InvokeFunctionUrl"
  function_name          = aws_lambda_function.gateway.function_name
  principal              = "*"
  function_url_auth_type = "NONE"
}

output "function_name" { value = aws_lambda_function.gateway.function_name }
output "function_url" { value = aws_lambda_function_url.gateway.function_url }
output "function_arn" { value = aws_lambda_function.gateway.arn }
