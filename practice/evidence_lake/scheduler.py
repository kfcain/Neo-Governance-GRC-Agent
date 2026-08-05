"""Run a full evidence collection + evaluation + Trust Center export cycle."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from practice.evidence_lake.collectors import COLLECTORS
from practice.evidence_lake.evaluate import build_trust_snapshot, evaluate_controls
from practice.evidence_lake.lake import DEFAULT_TRUST_EXPORT, EvidenceLake


def run_collection_cycle(
    *,
    collectors: list[str] | None = None,
    lake_root: Path | None = None,
    export_trust: bool = True,
    trust_export_dir: Path | None = None,
) -> dict[str, Any]:
    lake = EvidenceLake(root=lake_root)
    selected = collectors or list(COLLECTORS.keys())
    run_results: list[dict[str, Any]] = []
    for name in selected:
        fn = COLLECTORS.get(name)
        if not fn:
            run_results.append({"collector": name, "status": "unknown_collector"})
            continue
        run_results.append(fn(lake))

    evaluation = evaluate_controls(lake)
    snapshot = build_trust_snapshot(lake, evaluation)

    export_path = None
    if export_trust:
        dest = trust_export_dir or DEFAULT_TRUST_EXPORT
        export_path = str(lake.export_trust_center(dest))

    return {
        "runs": [
            {"run_id": r.get("run_id"), "collector": r.get("collector"), "status": r.get("status")}
            for r in run_results
            if isinstance(r, dict)
        ],
        "evaluation_summary": evaluation.get("summary"),
        "trust_sha256": snapshot.get("sha256"),
        "trust_export": export_path,
        "generated_at": snapshot.get("generated_at"),
    }


def main_summary(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=2)
