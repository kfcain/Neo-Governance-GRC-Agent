output "lab_mode" {
  value = var.lab_mode
}

output "budget_name" {
  value = module.budget.budget_name
}

output "evidence_bucket" {
  value       = module.evidence.bucket_id
  description = "Upload / CCM stores hashed evidence packs here."
}

output "agent_log_group" {
  value = module.observability.agent_log_group_name
}

output "findings_table" {
  value = module.observability.findings_table_name
}

output "gateway_function_url" {
  value       = module.gateway.function_url
  description = "POST agent invocation events (fake AI/MCP gateway)."
}

output "gateway_function_name" {
  value = module.gateway.function_name
}

output "ccm_function_name" {
  value = module.ccm.function_name
}

output "control_baselines_param" {
  value = module.observability.control_baselines_param_name
}

output "how_to_learn" {
  value = <<-EOT
    1) terraform apply -var='lab_mode=broken' -var='budget_alert_email=YOU@example.com'
    2) ./scripts/lab_invoke_gateway.sh broken   # emits leaky / incomplete traces
    3) ./scripts/lab_run_ccm.sh                 # continuous controls monitoring
    4) Read findings in DynamoDB + evidence pack in S3
    5) terraform apply -var='lab_mode=compliant'
    6) Re-run gateway + CCM — watch verdicts flip to pass
    7) terraform destroy                        # keep cost near $0
  EOT
}
