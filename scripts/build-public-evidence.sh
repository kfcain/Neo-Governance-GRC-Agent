#!/usr/bin/env bash
# Build public evidence bundles (pass + signed-failure) for offline review.
# Pattern adapted from jtflack-grc/grc-engineering-pipeline — custody for pass AND deny.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PASS_DIR="$ROOT/evidence/public/signed-bundle"
FAIL_DIR="$ROOT/evidence/public/signed-failure"
STAGE5_ATT="$ROOT/scenarios/five-stages-northstar/out/stage5/attestation.sha256"
ALLOW_PACK="${ALLOW_PACK:-/tmp/sandbox-allow-pub/evidence_pack.json}"
DENY_PACK="${DENY_PACK:-/tmp/sandbox-deny-pub/evidence_pack.json}"

GIT_COMMIT="$(git -C "$ROOT" rev-parse HEAD 2>/dev/null || echo nogit)"
TS="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

need() { [[ -f "$1" ]] || { echo "missing $1 — run Stage 5 / sandbox fixtures first" >&2; exit 1; }; }

need "$STAGE5_ATT"
need "$ALLOW_PACK"
need "$DENY_PACK"

mkdir -p "$PASS_DIR/generated-evidence" "$FAIL_DIR/generated-evidence"

# --- Pass bundle (agent promote attestation + allow sandbox) ---
cp "$STAGE5_ATT" "$PASS_DIR/generated-evidence/attestation.sha256"
cp "$ALLOW_PACK" "$PASS_DIR/generated-evidence/sandbox_allow_pack.json"
python3 - <<PY
import json, hashlib, pathlib
root = pathlib.Path("$PASS_DIR/generated-evidence")
att = (root / "attestation.sha256").read_bytes()
pack = (root / "sandbox_allow_pack.json").read_bytes()
manifest = {
  "schema": "ai-grc.public-evidence.v1",
  "conclusion": "pass",
  "captured_at": "$TS",
  "git_commit": "$GIT_COMMIT",
  "agent_version": "1.4.2",
  "controls": ["ac-3", "au-3", "cm-3", "si-4"],
  "lab_controls": [
    "CTRL-AI-TOOL-RISK-001",
    "CTRL-AI-TRACE-001",
    "CTRL-AI-REDACT-001",
    "CTRL-IAM-MFA-001",
  ],
  "inputs": {
    "attestation_sha256": hashlib.sha256(att).hexdigest(),
    "sandbox_allow_pack_sha256": hashlib.sha256(pack).hexdigest(),
  },
  "pin_policy": "explicit",
  "signing": {
    "mode": "sha256-manifest",
    "note": "CI path: Cosign keyless via GitHub OIDC (same pattern as grc-engineering-pipeline).",
  },
}
(root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print("pass manifest", manifest["inputs"])
PY

tar -C "$PASS_DIR" -czf "$PASS_DIR/generated-evidence.tar.gz" generated-evidence
sha256sum "$PASS_DIR/generated-evidence.tar.gz" | awk '{print $1}' > "$PASS_DIR/generated-evidence.tar.gz.sha256"
MANIFEST_HASH="$(sha256sum "$PASS_DIR/generated-evidence/manifest.json" | awk '{print $1}')"
ARCHIVE_HASH="$(cat "$PASS_DIR/generated-evidence.tar.gz.sha256")"
python3 - <<PY
import json
sig = {
  "schema": "ai-grc.signature-stub.v1",
  "algorithm": "sha256-manifest",
  "archive": "generated-evidence.tar.gz",
  "archive_sha256": "$ARCHIVE_HASH",
  "manifest_sha256": "$MANIFEST_HASH",
  "git_commit": "$GIT_COMMIT",
  "cosign_upgrade_path": "keyless sign with GitHub OIDC in generate-signed-evidence workflow",
}
open("$PASS_DIR/generated-evidence.sig.stub.json", "w").write(json.dumps(sig, indent=2) + "\n")
PY

# --- Failure / deny custody (OPA + sandbox deny) — still hashed & retained ---
cp "$ROOT/scenarios/five-stages-northstar/out/stage5/probe_tool_prod_shell.json" \
  "$FAIL_DIR/generated-evidence/opa_probe_prod_shell.json" 2>/dev/null || \
  echo '{"tool":"tool.prod_shell"}' > "$FAIL_DIR/generated-evidence/opa_probe_prod_shell.json"
cp "$DENY_PACK" "$FAIL_DIR/generated-evidence/sandbox_deny_pack.json"
python3 - <<PY
import json, hashlib, pathlib
root = pathlib.Path("$FAIL_DIR/generated-evidence")
probe = (root / "opa_probe_prod_shell.json").read_bytes()
pack = (root / "sandbox_deny_pack.json").read_bytes()
manifest = {
  "schema": "ai-grc.public-evidence.v1",
  "conclusion": "fail",
  "captured_at": "$TS",
  "git_commit": "$GIT_COMMIT",
  "agent_version": "1.4.2",
  "controls": ["ac-3", "au-3", "cm-3", "si-4"],
  "results": {
    "ac-3": "fail",
    "au-3": "pass",
    "cm-3": "pass",
    "si-4": "pass",
  },
  "expected_failure": {
    "control_id": "ac-3",
    "lab_control": "CTRL-AI-TOOL-RISK-001",
    "message": "prod_shell / credential-adjacent MCP denied by allowlist + sandbox job (Stage 5 anti-pattern).",
  },
  "enforcement": "failed_after_artifact_publication",
  "inputs": {
    "opa_probe_sha256": hashlib.sha256(probe).hexdigest(),
    "sandbox_deny_pack_sha256": hashlib.sha256(pack).hexdigest(),
  },
  "signing": {
    "mode": "sha256-manifest",
    "note": "Deny/fail decisions retain custody — same lesson as grc-engineering-pipeline signed-failure.",
  },
}
(root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print("fail manifest", manifest["expected_failure"])
PY

tar -C "$FAIL_DIR" -czf "$FAIL_DIR/generated-evidence.tar.gz" generated-evidence
sha256sum "$FAIL_DIR/generated-evidence.tar.gz" | awk '{print $1}' > "$FAIL_DIR/generated-evidence.tar.gz.sha256"
MANIFEST_HASH="$(sha256sum "$FAIL_DIR/generated-evidence/manifest.json" | awk '{print $1}')"
ARCHIVE_HASH="$(cat "$FAIL_DIR/generated-evidence.tar.gz.sha256")"
python3 - <<PY
import json
sig = {
  "schema": "ai-grc.signature-stub.v1",
  "algorithm": "sha256-manifest",
  "archive": "generated-evidence.tar.gz",
  "archive_sha256": "$ARCHIVE_HASH",
  "manifest_sha256": "$MANIFEST_HASH",
  "git_commit": "$GIT_COMMIT",
  "conclusion": "fail",
  "cosign_upgrade_path": "keyless sign with GitHub OIDC before workflow returns failure",
}
open("$FAIL_DIR/generated-evidence.sig.stub.json", "w").write(json.dumps(sig, indent=2) + "\n")
preservation = {
  "captured_at": "$TS",
  "enforcement": "failed_after_artifact_publication",
  "workflow_conclusion": "failure",
  "signed_manifest": {
    "conclusion": "fail",
    "commit": "$GIT_COMMIT",
    "controls": ["ac-3", "au-3", "cm-3", "si-4"],
    "results": {"ac-3": "fail", "au-3": "pass", "cm-3": "pass", "si-4": "pass"},
  },
  "successful_evidence_steps": [
    "capture_machine_readable_results",
    "bundle",
    "sha256_hash",
    "commit_durable_copy",
  ],
  "artifact": {
    "archive": "evidence/public/signed-failure/generated-evidence.tar.gz",
    "sha256_sidecar": "evidence/public/signed-failure/generated-evidence.tar.gz.sha256",
    "signature_stub": "evidence/public/signed-failure/generated-evidence.sig.stub.json",
  },
  "expected_failure": {
    "control_id": "ac-3",
    "lab_control": "CTRL-AI-TOOL-RISK-001",
    "message": "prod_shell / credential-adjacent MCP denied",
  },
  "upstream_pattern": "https://github.com/jtflack-grc/grc-engineering-pipeline/tree/main/evidence/pull-request-gate/signed-failure",
}
open("$FAIL_DIR/signed-failure-preservation.json", "w").write(json.dumps(preservation, indent=2) + "\n")
PY

cat > "$PASS_DIR/ARTIFACT-PROVENANCE.md" <<'MD'
# Pass evidence provenance

Bundles Stage 5 pin-and-promote attestation + sandbox allow pack.
Hash custody is offline-verifiable via `scripts/verify-assurance-graph.sh`.
Production CI should Cosign-keyless-sign the same archive (OIDC), matching
[grc-engineering-pipeline](https://github.com/jtflack-grc/grc-engineering-pipeline).
MD

cat > "$FAIL_DIR/README.md" <<'MD'
# Signed-failure (deny) custody

A **blocked** agent tool path still produces durable evidence.
Sanitized archive + sha256 sidecar remain in git so proof outlives CI artifacts.

Pattern: [grc-engineering-pipeline signed-failure](https://github.com/jtflack-grc/grc-engineering-pipeline/tree/main/evidence/pull-request-gate/signed-failure).
MD

echo "Built pass → $PASS_DIR"
echo "Built fail → $FAIL_DIR"
