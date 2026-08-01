resource "random_id" "suffix" {
  byte_length = 3
}

module "budget" {
  source           = "./modules/budget"
  name_prefix      = var.name_prefix
  budget_limit_usd = var.budget_limit_usd
  alert_email      = var.budget_alert_email
  suffix           = random_id.suffix.hex
}

module "evidence" {
  source       = "./modules/evidence"
  name_prefix  = var.name_prefix
  suffix       = random_id.suffix.hex
  is_compliant = local.is_compliant
}

module "observability" {
  source              = "./modules/observability"
  name_prefix         = var.name_prefix
  suffix              = random_id.suffix.hex
  log_retention_days  = var.log_retention_days
  enable_cloudtrail   = var.enable_cloudtrail
  evidence_bucket_id  = module.evidence.bucket_id
  evidence_bucket_arn = module.evidence.bucket_arn
  control_baselines   = local.control_baselines
}

module "identity" {
  source                 = "./modules/identity"
  name_prefix            = var.name_prefix
  suffix                 = random_id.suffix.hex
  is_compliant           = local.is_compliant
  evidence_bucket_arn    = module.evidence.bucket_arn
  operator_principal_arn = var.operator_principal_arn
}

module "gateway" {
  source               = "./modules/gateway"
  name_prefix          = var.name_prefix
  suffix               = random_id.suffix.hex
  is_compliant         = local.is_compliant
  agent_log_group_name = module.observability.agent_log_group_name
  agent_log_group_arn  = module.observability.agent_log_group_arn
  evidence_bucket_name = module.evidence.bucket_id
  evidence_bucket_arn  = module.evidence.bucket_arn
  lambda_role_arn      = module.identity.gateway_role_arn
}

module "ccm" {
  source                  = "./modules/ccm"
  name_prefix             = var.name_prefix
  suffix                  = random_id.suffix.hex
  lab_mode                = var.lab_mode
  schedule_expression     = var.ccm_schedule_expression
  evidence_bucket_name    = module.evidence.bucket_id
  evidence_bucket_arn     = module.evidence.bucket_arn
  agent_log_group_name    = module.observability.agent_log_group_name
  findings_table_name     = module.observability.findings_table_name
  findings_table_arn      = module.observability.findings_table_arn
  control_baselines_param = module.observability.control_baselines_param_name
  trail_name              = module.observability.trail_name
  gateway_function_name   = module.gateway.function_name
  gateway_role_name       = module.identity.gateway_role_name
  runtime_role_name       = module.identity.runtime_role_name
  lambda_role_arn         = module.identity.ccm_role_arn
  alert_topic_arn         = module.budget.alert_topic_arn
  enable_cloudtrail       = var.enable_cloudtrail
}
