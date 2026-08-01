#!/usr/bin/env python3
"""Nightly Okta MFA CCM collector (lab simulation).

Real life: runs in GitHub Actions after OIDC → AWS role assumption,
reads SSWS token from Secrets Manager, calls Okta APIs, writes a
PII-minimized evidence pack + sha256 manifest to S3.

Here we read fixtures/okta_users_synthetic.json and write to scenarios/.../out/.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "fixtures" / "okta_users_synthetic.json"
OUT = ROOT / "out" / "stage2"

STRONG = {"okta:push", "webauthn", "token:software:totp", "u2f", "webauthn"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def has_strong_factor(factors: list[str]) -> bool:
    return any(f in STRONG or f.startswith("token:software:totp") for f in factors)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    raw = json.loads(FIXTURE.read_text())
    users = [
        u
        for u in raw["users"]
        if u.get("status") == "ACTIVE" and u.get("userType") != "SharedMailbox"
    ]
    strong = [u for u in users if has_strong_factor(u.get("factors", []))]
    rate = len(strong) / len(users) if users else 0.0
    threshold = 0.99
    status = "pass" if rate >= threshold else "fail"

    # Evidence object — no emails, no names; only hashed user ids optional
    measurement = {
        "control_id": "CTRL-IAM-MFA-001",
        "collected_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {
            "system": "okta",
            "tenant": raw.get("tenant"),
            "snapshot_at": raw.get("snapshot_at"),
            "api": ["GET /api/v1/users", "GET /api/v1/users/{id}/factors"],
        },
        "metric": {
            "expression": "strong_factors / ACTIVE_users",
            "numerator": len(strong),
            "denominator": len(users),
            "rate": round(rate, 6),
            "threshold": threshold,
            "comparison": "gte",
        },
        "result": status,
        "failing_user_ids_hashed": [
            sha256_bytes(u["id"].encode())[:16]
            for u in users
            if not has_strong_factor(u.get("factors", []))
        ],
        "collector": {
            "job": "ccm-okta-mfa",
            "auth": "github_oidc→aws_role→secretsmanager:ccm/okta/api-token",
            "identity_pattern": "CI OIDC + PutObject-only role (Stage 2 correct answer)",
        },
    }

    measurement_path = OUT / "measurement.json"
    measurement_path.write_text(json.dumps(measurement, indent=2) + "\n")

    # Custody manifest — what auditors get
    pack = {
        "pack_id": f"CTRL-IAM-MFA-001-{measurement['collected_at'].replace(':', '')}",
        "control_id": "CTRL-IAM-MFA-001",
        "artifacts": [
            {
                "name": "measurement.json",
                "sha256": sha256_file(measurement_path),
                "content_type": "application/json",
            }
        ],
        "bindings": [
            {"framework": "SOC2", "refs": ["CC6.1", "CC6.6"]},
            {"framework": "ISO-27001", "refs": ["A.8.5"]},
        ],
        "custody": {
            "writer_role": "arn:aws:iam::111122223333:role/ccm-okta-mfa-github",
            "destination": "s3://northstar-ccm-evidence-prod/CTRL-IAM-MFA-001/",
            "encryption": "aws:kms",
        },
        "result": status,
        "rate": measurement["metric"]["rate"],
    }
    pack_path = OUT / "evidence_pack.json"
    pack_bytes = json.dumps(pack, indent=2) + "\n"
    pack_path.write_text(pack_bytes)
    pack["pack_sha256"] = sha256_bytes(pack_bytes.encode())
    # rewrite with self-hash of artifacts only; pack_sha256 is of canonical without itself
    pack_path.write_text(json.dumps(pack, indent=2) + "\n")

    print(json.dumps({"stage": 2, "result": status, "rate": rate, "pack": str(pack_path)}, indent=2))
    return 0 if status == "pass" else 2


if __name__ == "__main__":
    sys.exit(main())
