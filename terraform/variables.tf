variable "aws_region" {
  type        = string
  description = "AWS region for the lab (prefer one region only)."
  default     = "us-east-1"
}

variable "lab_mode" {
  type        = string
  description = "compliant = controls pass; broken = intentional drift for CCM learning."
  default     = "broken"
  validation {
    condition     = contains(["compliant", "broken"], var.lab_mode)
    error_message = "lab_mode must be compliant or broken."
  }
}

variable "name_prefix" {
  type        = string
  description = "Short prefix for resource names."
  default     = "ai-grc"
}

variable "budget_limit_usd" {
  type        = number
  description = "Monthly AWS budget hard target for this lab account/project tag."
  default     = 5
}

variable "budget_alert_email" {
  type        = string
  description = "Email for budget + finding alerts. Empty skips email subscription."
  default     = ""
}

variable "ccm_schedule_expression" {
  type        = string
  description = "EventBridge schedule for CCM evaluator. Use rate(1 day) to stay cheap; rate(15 minutes) for demos."
  default     = "rate(1 day)"
}

variable "log_retention_days" {
  type        = number
  description = "CloudWatch log retention — keep short to control cost."
  default     = 7
  validation {
    condition     = contains([1, 3, 5, 7, 14], var.log_retention_days)
    error_message = "Use a short retention (1/3/5/7/14) for lab cost control."
  }
}

variable "enable_cloudtrail" {
  type        = bool
  description = "Create a management-events CloudTrail (first copy free)."
  default     = true
}

variable "operator_principal_arn" {
  type        = string
  description = "Optional IAM principal ARN allowed to assume the lab operator role. Empty skips trust."
  default     = ""
}
