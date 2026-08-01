#!/usr/bin/env python3
"""Build a Braintrust-style FUNNEL summary from recent HF evidence packs.

Maps sessions → deterministic audit (control fails) vs auto-pass candidates,
with a random-audit sample of auto-pass packs — matching the Sankey pattern:
All → class → confidence/verdict → Random Audit | Deterministic Audit | Auto-Passed.
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "practice" / "evidence"
OUT = ROOT / "practice" / "funnel" / "out"


def main() -> None:
    packs = sorted(EVIDENCE.glob("hf-*/evidence_pack.json"))
    all_claims = []
    for p in packs:
        data = json.loads(p.read_text())
        fails = [e["control_id"] for e in data.get("evaluations", []) if e.get("verdict") != "pass"]
        all_claims.append(
            {
                "pack": str(p),
                "scenario": data.get("scenario"),
                "verdict": data.get("verdict"),
                "failed_controls": fails,
                "bucket": "deterministic_audit" if fails else "auto_pass_candidate",
            }
        )

    auto = [c for c in all_claims if c["bucket"] == "auto_pass_candidate"]
    det = [c for c in all_claims if c["bucket"] == "deterministic_audit"]
    rng = random.Random(42)
    sample_n = max(1, len(auto) // 5) if auto else 0
    random_audit = rng.sample(auto, sample_n) if sample_n else []
    for c in random_audit:
        c["bucket"] = "random_audit"

    funnel = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "pattern": "All sessions → verdict class → Deterministic Audit | Random Audit | Auto-Passed",
        "inspired_by": "Braintrust-style eval funnel / Topics audit routing",
        "counts": {
            "all": len(all_claims),
            "deterministic_audit": len(det),
            "random_audit": len(random_audit),
            "auto_pass_eligible": len(auto) - len(random_audit),
        },
        "nodes": all_claims,
        "notes": [
            "Deterministic audit = any CTRL fail (TRACE gap, TOOL-RISK, REDACT).",
            "Random audit = sample of clean packs for human custody review.",
            "Auto-pass = remaining clean packs (still subject to freshness SLO on the control board).",
        ],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "funnel.json"
    path.write_text(json.dumps(funnel, indent=2))
    print(json.dumps({"funnel": str(path), **funnel["counts"]}, indent=2))


if __name__ == "__main__":
    main()
