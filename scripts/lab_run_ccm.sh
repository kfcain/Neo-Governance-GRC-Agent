#!/usr/bin/env bash
# Run continuous controls monitoring once and print the payload.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/terraform"

FN="$(terraform output -raw ccm_function_name)"
REGION="${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-1}}"
if [[ -f terraform.tfvars ]]; then
  R=$(grep -E '^\s*aws_region' terraform.tfvars | sed -E 's/.*=\s*"([^"]+)".*/\1/' || true)
  [[ -n "${R:-}" ]] && REGION="$R"
fi

echo "Invoking $FN in $REGION"
printf '{}' > /tmp/ai-grc-ccm-payload.json
aws lambda invoke \
  --region "$REGION" \
  --function-name "$FN" \
  --cli-binary-format raw-in-base64-out \
  --payload file:///tmp/ai-grc-ccm-payload.json \
  /tmp/ai-grc-ccm-out.json >/tmp/ai-grc-ccm-meta.json
python3 - <<'PY'
import json
print(json.dumps(json.load(open("/tmp/ai-grc-ccm-out.json")), indent=2))
PY
