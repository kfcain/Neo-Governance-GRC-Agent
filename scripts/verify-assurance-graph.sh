#!/usr/bin/env bash
# Verifies control claim ↔ OSCAL ↔ hashed evidence (pass + deny) form one graph.
# Adapted from public GRC engineering pipeline patterns scripts/verify-assurance-graph.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROFILE="$ROOT/oscal/profiles/ai-grc-lab/profile.json"
COMPONENT="$ROOT/oscal/component-definitions/ai-grc-lab/component-definition.json"
PASS_EVIDENCE="$ROOT/evidence/public/signed-bundle/generated-evidence.tar.gz"
PASS_SIG="$ROOT/evidence/public/signed-bundle/generated-evidence.sig.stub.json"
PASS_HASH="$ROOT/evidence/public/signed-bundle/generated-evidence.tar.gz.sha256"
FAIL_EVIDENCE="$ROOT/evidence/public/signed-failure/generated-evidence.tar.gz"
FAIL_SIG="$ROOT/evidence/public/signed-failure/generated-evidence.sig.stub.json"
FAIL_HASH="$ROOT/evidence/public/signed-failure/generated-evidence.tar.gz.sha256"
FAIL_PRESERVE="$ROOT/evidence/public/signed-failure/signed-failure-preservation.json"
EXPECTED_CONTROLS='["ac-3","au-3","cm-3","si-4"]'

fail() {
  echo "ASSURANCE GRAPH FAILED: $*" >&2
  exit 1
}

for command in jq tar sha256sum realpath mktemp; do
  command -v "$command" >/dev/null 2>&1 || fail "$command is required"
done

for file in "$PROFILE" "$COMPONENT" "$PASS_EVIDENCE" "$PASS_SIG" "$PASS_HASH" \
            "$FAIL_EVIDENCE" "$FAIL_SIG" "$FAIL_HASH" "$FAIL_PRESERVE"; do
  [[ -f "$file" ]] || fail "required file not found: $file"
done

echo "== OSCAL profile / component control scope =="
profile_controls="$(jq -c '[.profile.imports[]."include-controls"[]."with-ids"[] ] | unique | sort' "$PROFILE")"
[[ "$profile_controls" == "$EXPECTED_CONTROLS" ]] || fail "profile controls $profile_controls != $EXPECTED_CONTROLS"

component_controls="$(jq -c '[.["component-definition"].components[]."control-implementations"[]."implemented-requirements"[]."control-id"] | unique | sort' "$COMPONENT")"
[[ "$component_controls" == "$EXPECTED_CONTROLS" ]] || fail "component controls $component_controls != $EXPECTED_CONTROLS"

echo "== OSCAL evidence links resolve to pass archive =="
mapfile -t evidence_hrefs < <(
  jq -r '.["component-definition"].components[]."control-implementations"[]."implemented-requirements"[] |
    .links[] | select(.rel == "evidence") | .href' "$COMPONENT"
)
[[ "${#evidence_hrefs[@]}" -eq 4 ]] || fail "expected 4 evidence links, got ${#evidence_hrefs[@]}"
component_dir="$(dirname "$COMPONENT")"
canonical_evidence="$(realpath "$PASS_EVIDENCE")"
for href in "${evidence_hrefs[@]}"; do
  resolved="$(realpath -m "$component_dir/$href")"
  [[ "$resolved" == "$canonical_evidence" ]] || fail "evidence link mismatch: $href -> $resolved"
done

verify_archive() {
  local label="$1" archive="$2" sidecar="$3" stub="$4" expect_conclusion="$5"
  echo "== Verify $label archive hash + manifest =="
  local actual expected
  actual="$(sha256sum "$archive" | awk '{print $1}')"
  expected="$(tr -d '[:space:]' < "$sidecar")"
  [[ "$actual" == "$expected" ]] || fail "$label archive hash mismatch"
  stub_hash="$(jq -r '.archive_sha256' "$stub")"
  [[ "$stub_hash" == "$actual" ]] || fail "$label signature stub archive_sha256 mismatch"

  local tmp
  tmp="$(mktemp -d)"
  tar -xzf "$archive" -C "$tmp"
  jq -e --arg c "$expect_conclusion" '.conclusion == $c' "$tmp/generated-evidence/manifest.json" >/dev/null \
    || fail "$label manifest conclusion != $expect_conclusion"
  jq -e --argjson controls "$EXPECTED_CONTROLS" \
    '(.controls | unique | sort) == $controls' "$tmp/generated-evidence/manifest.json" >/dev/null \
    || fail "$label manifest controls mismatch"
  local mhash
  mhash="$(sha256sum "$tmp/generated-evidence/manifest.json" | awk '{print $1}')"
  [[ "$(jq -r '.manifest_sha256' "$stub")" == "$mhash" ]] || fail "$label manifest_sha256 mismatch"
  rm -rf "$tmp"
  echo "CHAIN INTACT ($label)"
}

verify_archive "pass" "$PASS_EVIDENCE" "$PASS_HASH" "$PASS_SIG" "pass"
verify_archive "fail" "$FAIL_EVIDENCE" "$FAIL_HASH" "$FAIL_SIG" "fail"

echo "== Signed-failure preservation record =="
jq -e '.enforcement == "failed_after_artifact_publication" and
       .signed_manifest.conclusion == "fail" and
       .expected_failure.lab_control == "CTRL-AI-TOOL-RISK-001"' "$FAIL_PRESERVE" >/dev/null \
  || fail "signed-failure-preservation.json invalid"

echo "== Lab differentiators present =="
jq -e '.["component-definition"].components[0].props[] | select(.name=="lab-differentiator")' "$COMPONENT" >/dev/null \
  || fail "missing lab-differentiator props (AI/agent coverage)"

echo "ASSURANCE GRAPH VERIFIED"
echo "Pass + deny custody OK · OSCAL links OK · offline (no AWS credentials)"
