#!/usr/bin/env bash
# Tear down everything — keep lab cost near zero.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/terraform"
terraform destroy -auto-approve
echo "Lab destroyed."
