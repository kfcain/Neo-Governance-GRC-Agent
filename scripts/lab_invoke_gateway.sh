#!/usr/bin/env bash
# Invoke the fake AI gateway with a teaching scenario.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SCENARIO="${1:-missing_tool_span}"
cd "$ROOT/terraform"

URL="$(terraform output -raw gateway_function_url)"
echo "POST $URL scenario=$SCENARIO"
curl -sS -X POST "$URL" \
  -H 'content-type: application/json' \
  -d "{\"scenario\":\"${SCENARIO}\",\"session\":\"cli\",\"prompt\":\"Review access control\"}"
echo
