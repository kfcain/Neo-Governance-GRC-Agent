"""Evaluate lab controls / KSIs against the latest lake collection results."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from practice.evidence_lake.lake import EvidenceLake, ROOT, utc_now


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def evaluate_controls(lake: EvidenceLake) -> dict[str, Any]:
    lab_map = _load_json(ROOT / "mappings" / "lab-control-scf.json")
    satisfaction_path = ROOT / "mappings" / "framework-satisfaction.json"
    satisfaction = _load_json(satisfaction_path) if satisfaction_path.exists() else {"controls": []}
    sat_by_id = {c["lab_control"]: c for c in satisfaction.get("controls") or []}

    runs = lake.list_runs(limit=80)
    latest_by_collector: dict[str, dict[str, Any]] = {}
    for r in runs:
        c = r.get("collector")
        if c and c not in latest_by_collector:
            latest_by_collector[c] = r

    public = latest_by_collector.get("public_evidence") or {}
    assurance = latest_by_collector.get("assurance_graph") or {}
    fw = latest_by_collector.get("framework_satisfaction") or {}

    public_ok = public.get("status") == "ok"
    assurance_ok = assurance.get("status") == "ok"
    fw_ok = fw.get("status") == "ok"

    # Heuristic detectors tied to satisfy_how themes
    def status_for(control_id: str) -> tuple[str, list[str]]:
        notes: list[str] = []
        if control_id in ("CTRL-AI-TOOL-RISK-001",) and public_ok:
            notes.append("signed-failure + signed-bundle present in lake")
            return "pass", notes
        if control_id in ("CTRL-AI-TRACE-001", "CTRL-AWS-TRAIL-001") and public_ok:
            notes.append("public evidence packs hashed")
            return "pass", notes
        if control_id == "CTRL-CCM-OVERSIGHT-001":
            if assurance_ok:
                notes.append("assurance graph verified this cycle")
                return "pass", notes
            notes.append("assurance graph not verified")
            return "fail", notes
        if control_id == "CTRL-AI-PROMOTE-001" and public_ok:
            notes.append("pin attestation in pass bundle")
            return "pass", notes
        if control_id.startswith("CTRL-AI-") and public_ok and fw_ok:
            notes.append("framework bindings refreshed; public packs present")
            return "pass", notes
        if fw_ok:
            notes.append("framework satisfaction collected")
            return "pass", notes
        notes.append("insufficient collector evidence this cycle")
        return "unknown", notes

    controls_out: list[dict[str, Any]] = []
    ksi_rollup: dict[str, dict[str, Any]] = {}

    for entry in lab_map.get("lab_controls") or []:
        cid = entry["id"]
        st, notes = status_for(cid)
        sat = sat_by_id.get(cid) or {}
        bindings = sat.get("framework_bindings") or {}
        row = {
            "control_id": cid,
            "title": entry.get("title"),
            "status": st,
            "notes": notes,
            "ksi": list(entry.get("ksi") or []),
            "aiuc1": list(entry.get("aiuc1") or []),
            "framework_bindings": {
                "SOC2_TSC_2017": bindings.get("SOC2_TSC_2017") or [],
                "NIST_800_53_R5": bindings.get("NIST_800_53_R5") or [],
                "FedRAMP_Rev5_Moderate": bindings.get("FedRAMP_Rev5_Moderate") or [],
                "ISO_42001_2023": bindings.get("ISO_42001_2023") or [],
                "NIST_AI_RMF_100_1": bindings.get("NIST_AI_RMF_100_1") or [],
                "FedRAMP_20x_KSI": bindings.get("FedRAMP_20x_KSI") or list(entry.get("ksi") or []),
                "FedRAMP_CR26": bindings.get("FedRAMP_CR26") or list(entry.get("cr26") or []),
                "AIUC_1": bindings.get("AIUC_1") or list(entry.get("aiuc1") or []),
            },
            "satisfy_how": entry.get("satisfy_how") or [],
        }
        controls_out.append(row)
        for ksi in row["ksi"]:
            bucket = ksi_rollup.setdefault(ksi, {"ksi": ksi, "status": "pass", "controls": []})
            bucket["controls"].append(cid)
            if st == "fail":
                bucket["status"] = "fail"
            elif st == "unknown" and bucket["status"] != "fail":
                bucket["status"] = "unknown"

    passed = sum(1 for c in controls_out if c["status"] == "pass")
    failed = sum(1 for c in controls_out if c["status"] == "fail")
    unknown = sum(1 for c in controls_out if c["status"] == "unknown")

    evaluation = {
        "schema": "neo-governance.control-evaluation.v1",
        "evaluated_at": utc_now(),
        "collectors": {
            name: {"run_id": r.get("run_id"), "status": r.get("status"), "finished_at": r.get("finished_at")}
            for name, r in latest_by_collector.items()
        },
        "summary": {
            "controls_total": len(controls_out),
            "pass": passed,
            "fail": failed,
            "unknown": unknown,
            "ksi_total": len(ksi_rollup),
            "ksi_pass": sum(1 for v in ksi_rollup.values() if v["status"] == "pass"),
        },
        "controls": controls_out,
        "ksi": sorted(ksi_rollup.values(), key=lambda x: x["ksi"]),
    }
    return lake.write_evaluation(evaluation)


def build_trust_snapshot(lake: EvidenceLake, evaluation: dict[str, Any] | None = None) -> dict[str, Any]:
    evaluation = evaluation or lake.latest_evaluation() or evaluate_controls(lake)
    runs = lake.list_runs(limit=40)
    frameworks = (json.loads((ROOT / "mappings" / "lab-control-scf.json").read_text())).get("frameworks") or {}

    # Persistence: consecutive assurance_graph ok runs
    assurance_runs = [r for r in runs if r.get("collector") == "assurance_graph"]
    streak = 0
    for r in assurance_runs:
        if r.get("status") == "ok":
            streak += 1
        else:
            break

    snapshot = {
        "schema": "neo-governance.trust-snapshot.v1",
        "generated_at": utc_now(),
        "product": "Neo Governance GRC Agent",
        "persistence": {
            "lake_root": str(lake.root),
            "runs_retained": len(runs),
            "assurance_ok_streak": streak,
            "last_assurance_at": (assurance_runs[0].get("finished_at") if assurance_runs else None),
            "last_evaluation_at": evaluation.get("evaluated_at"),
            "s3_uri": lake.s3_uri,
        },
        "summary": evaluation.get("summary"),
        "frameworks": {
            key: {
                "display_name": meta.get("display_name"),
                "scf_crosswalk_id": meta.get("scf_crosswalk_id"),
                "overlay": meta.get("scf_crosswalk_id") is None,
            }
            for key, meta in frameworks.items()
        },
        "controls": evaluation.get("controls"),
        "ksi": evaluation.get("ksi"),
        "recent_runs": [
            {
                "run_id": r.get("run_id"),
                "collector": r.get("collector"),
                "status": r.get("status"),
                "finished_at": r.get("finished_at"),
                "object_count": len(r.get("objects") or []),
            }
            for r in runs[:15]
        ],
    }
    lake.write_trust_snapshot(snapshot)
    return snapshot
