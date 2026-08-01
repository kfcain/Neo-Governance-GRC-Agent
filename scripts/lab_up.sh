#!/usr/bin/env bash
# Bring up the AWS teaching lab (broken by default).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/terraform"

EMAIL="${BUDGET_EMAIL:-}"
MODE="${LAB_MODE:-broken}"

ARGS=(-auto-approve -var="lab_mode=${MODE}")
if [[ -n "$EMAIL" ]]; then
  ARGS+=(-var="budget_alert_email=${EMAIL}")
fi
if [[ -f terraform.tfvars ]]; then
  echo "Using terraform.tfvars"
fi

terraform init -upgrade
terraform apply "${ARGS[@]}"
terraform output
echo
echo "Next: ./scripts/lab_invoke_gateway.sh missing_tool_span"
echo "Then: ./scripts/lab_run_ccm.sh"
