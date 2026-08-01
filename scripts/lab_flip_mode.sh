#!/usr/bin/env bash
# Flip lab_mode and re-apply (teaching: broken -> compliant).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODE="${1:-compliant}"
cd "$ROOT/terraform"
terraform apply -auto-approve -var="lab_mode=${MODE}"
terraform output lab_mode
echo "Re-invoke gateway + CCM to see verdicts change."
