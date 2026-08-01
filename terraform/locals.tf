locals {
  is_compliant = var.lab_mode == "compliant"
  common_tags = {
    Project    = "ai-grc-lab"
    LabMode    = var.lab_mode
    CostCenter = "learning"
  }
  control_baselines = {
    "CTRL-AWS-S3-PUBLIC-001" = {
      title              = "Evidence bucket blocks public access"
      required           = true
      framework_bindings = ["SOC2:CC6.1", "ISO-27001:A.8.1", "NIST-800-53:AC-3", "FedRAMP-20x-KSI:Access"]
    }
    "CTRL-AWS-S3-ENCRYPT-001" = {
      title              = "Evidence bucket enforces encryption"
      required           = true
      framework_bindings = ["SOC2:CC6.1", "ISO-27001:A.8.24", "NIST-800-53:SC-28"]
    }
    "CTRL-AWS-TRAIL-001" = {
      title              = "CloudTrail management events enabled"
      required           = var.enable_cloudtrail
      framework_bindings = ["SOC2:CC7.2", "NIST-800-53:AU-2", "FedRAMP-20x-KSI:Logging-Continuous"]
    }
    "CTRL-AI-TRACE-001" = {
      title              = "Agent gateway emits agent/llm/tool/retrieval spans"
      required           = true
      framework_bindings = ["NIST-AI-RMF:MEASURE-2.3", "ISO-42001:A.6.2.6", "EU-AI-Act:Art.12", "SOC2:CC7.2"]
    }
    "CTRL-AI-REDACT-001" = {
      title              = "Gateway redacts secrets before logging"
      required           = true
      framework_bindings = ["NIST-AI-RMF:GOVERN-1.5", "ISO-42001:A.7.3", "EU-AI-Act:Art.15", "SOC2:CC6.1"]
    }
    "CTRL-AWS-IAM-LEASTPRIV-001" = {
      title              = "Lab runtime role is not AdministratorAccess"
      required           = true
      framework_bindings = ["SOC2:CC6.3", "NIST-800-53:AC-6", "CIS:5.1"]
    }
    "CTRL-TPRM-INVENTORY-001" = {
      title              = "Production AI paths have a current AIBOM"
      required           = true
      framework_bindings = ["ISO-42001:A.10", "NIST-AI-RMF:GOVERN-6", "EU-AI-Act:Art.25", "SOC2:CC9.2"]
    }
    "CTRL-TPRM-MODEL-CHANGE-001" = {
      title              = "Observed model/provider matches approved AIBOM"
      required           = true
      framework_bindings = ["ISO-42001:A.6", "NIST-AI-RMF:MANAGE-2", "EU-AI-Act:Art.25"]
    }
    "CTRL-TPRM-HALLUCINATION-001" = {
      title              = "Hallucination eval under autonomy-scoped threshold"
      required           = true
      framework_bindings = ["NIST-AI-RMF:MEASURE-2.3", "ISO-42001:A.6.2.4", "EU-AI-Act:Art.15"]
    }
  }
}
