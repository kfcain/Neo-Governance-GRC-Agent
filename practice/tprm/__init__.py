"""TPRM assessor — compare declared AIBOM to observed AI dependency telemetry."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
AIBOM_DIR = Path(__file__).resolve().parent / "aibom"
PACKET_DIR = Path(__file__).resolve().parent / "packets"
CONTROLS_DIR = ROOT / "practice" / "controls"
OBSERVED_DIR = Path(__file__).resolve().parent / "observed"

SCENARIOS = {
    "baseline": {},
    "model_swap": {
        "observed_model_version": "2026-07-28-silent",
        "observed_provider": "lab-provider",
    },
    "hallucination_regression": {
        "observed_hallucination_rate": 0.15,
    },
    "modality_expand": {
        "observed_modalities": ["text", "image"],
    },
    "training_enabled": {
        "observed_training_on_customer_data": True,
    },
    "new_mcp": {
        "observed_connectors": [{"name": "unsanctioned-mcp", "provider": "shadow"}],
    },
}


def _sha(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def _controls() -> list[dict]:
    out = []
    for p in sorted(CONTROLS_DIR.glob("CTRL-TPRM-*.json")):
        out.append(_load_json(p))
    return out


def seed() -> None:
    AIBOM_DIR.mkdir(parents=True, exist_ok=True)
    PACKET_DIR.mkdir(parents=True, exist_ok=True)
    OBSERVED_DIR.mkdir(parents=True, exist_ok=True)
    # Default observed telemetry matches approved AIBOM
    aibom = _load_json(AIBOM_DIR / "acme-copilot.json")
    observed = {
        "vendor_id": aibom["vendor_id"],
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "model_name": aibom["models"][0]["name"],
        "model_version": aibom["models"][0]["version"],
        "provider": aibom["models"][0]["provider"],
        "modalities": list(aibom["modalities"]),
        "training_on_customer_data": aibom["training_on_customer_data"],
        "connectors": list(aibom.get("connectors", [])),
        "hallucination_rate": aibom["eval_harness"]["hallucination_rate"],
        "autonomy_level": aibom["autonomy_level"],
        "source": "gateway_telemetry_sim",
    }
    path = OBSERVED_DIR / "acme-copilot.json"
    path.write_text(json.dumps(observed, indent=2) + "\n")
    print(json.dumps({"seeded": str(path), "aibom": str(AIBOM_DIR / "acme-copilot.json")}, indent=2))


def _apply_scenario(observed: dict, scenario: str) -> dict:
    obs = copy.deepcopy(observed)
    patch = SCENARIOS.get(scenario, {})
    if "observed_model_version" in patch:
        obs["model_version"] = patch["observed_model_version"]
    if "observed_provider" in patch:
        obs["provider"] = patch["observed_provider"]
    if "observed_hallucination_rate" in patch:
        obs["hallucination_rate"] = patch["observed_hallucination_rate"]
    if "observed_modalities" in patch:
        obs["modalities"] = patch["observed_modalities"]
    if "observed_training_on_customer_data" in patch:
        obs["training_on_customer_data"] = patch["observed_training_on_customer_data"]
    if "observed_connectors" in patch:
        obs["connectors"] = patch["observed_connectors"]
    obs["scenario"] = scenario
    return obs


def _eval_inventory(aibom: dict, control: dict) -> dict:
    missing = [f for f in control["baseline"]["required_fields"] if not aibom.get(f)]
    return {
        "control_id": control["id"],
        "verdict": "pass" if not missing else "fail",
        "reasons": ["complete"] if not missing else [f"missing:{','.join(missing)}"],
        "bindings": control.get("bindings", []),
    }


def _eval_notrain(aibom: dict, observed: dict, control: dict) -> dict:
    declared_ok = (aibom.get("training_on_customer_data") is False) and aibom.get("contracts", {}).get("no_train_clause") is True
    observed_ok = observed.get("training_on_customer_data") is False
    ok = declared_ok and observed_ok
    reasons = []
    if not declared_ok:
        reasons.append("declaration_or_contract_gap")
    if not observed_ok:
        reasons.append("observed_training_enabled")
    if ok:
        reasons.append("no_train_holds")
    return {
        "control_id": control["id"],
        "verdict": "pass" if ok else "fail",
        "reasons": reasons,
        "bindings": control.get("bindings", []),
    }


def _eval_model_change(aibom: dict, observed: dict, control: dict) -> dict:
    approved = aibom["models"][0]
    version_ok = observed.get("model_version") == approved.get("version")
    provider_ok = observed.get("provider") == approved.get("provider")
    name_ok = observed.get("model_name") == approved.get("name")
    ok = version_ok and provider_ok and name_ok
    reasons = []
    if not name_ok:
        reasons.append("model_name_drift")
    if not version_ok:
        reasons.append(f"model_version_drift:{observed.get('model_version')}")
    if not provider_ok:
        reasons.append("provider_drift")
    if ok:
        reasons.append("matches_aibom")
    return {
        "control_id": control["id"],
        "verdict": "pass" if ok else "fail",
        "reasons": reasons,
        "bindings": control.get("bindings", []),
        "escalation_trigger": "model_swap" if not ok else None,
    }


def _eval_hallucination(aibom: dict, observed: dict, control: dict) -> dict:
    rate = float(observed.get("hallucination_rate", 1.0))
    autonomy = observed.get("autonomy_level") or aibom.get("autonomy_level")
    threshold = float(control["baseline"]["max_hallucination_rate"])
    if autonomy not in {"draft_only", "suggest_only"}:
        threshold = float(control["baseline"]["act_requires_stricter"])
    ok = rate <= threshold
    return {
        "control_id": control["id"],
        "verdict": "pass" if ok else "fail",
        "reasons": [
            f"rate={rate}",
            f"threshold={threshold}",
            f"autonomy={autonomy}",
            "within_threshold" if ok else "hallucination_regression",
        ],
        "bindings": control.get("bindings", []),
        "escalation_trigger": "hallucination_regression" if not ok else None,
    }


def _eval_escalation(aibom: dict, observed: dict, control: dict, prior: list[dict]) -> dict:
    owner = (aibom.get("owners") or {}).get("escalation")
    triggers = [p.get("escalation_trigger") for p in prior if p.get("escalation_trigger")]
    # modality expand
    approved_mods = set(aibom.get("modalities") or [])
    observed_mods = set(observed.get("modalities") or [])
    if observed_mods - approved_mods:
        triggers.append("modality_expand")
    # new connector
    if observed.get("connectors") and observed.get("connectors") != aibom.get("connectors"):
        triggers.append("new_subprocessor")
    triggers = sorted({t for t in triggers if t})
    has_owner = bool(owner)
    # Pass if either no triggers, or triggers present AND owner named (detectability of path).
    # Fail if triggers and no owner — cannot escalate.
    if triggers and not has_owner:
        verdict = "fail"
        reasons = ["triggers_without_owner", f"triggers:{','.join(triggers)}"]
    elif triggers and has_owner:
        verdict = "fail"  # still fail overall risk state but control on escalation *path* can pass
        # Split: escalation control passes when owner exists to handle triggers
        verdict = "pass"
        reasons = ["escalation_path_ready", f"owner={owner}", f"triggers:{','.join(triggers)}"]
    else:
        verdict = "pass" if has_owner else "fail"
        reasons = ["no_triggers", f"owner={owner}"] if has_owner else ["missing_escalation_owner"]
    return {
        "control_id": control["id"],
        "verdict": verdict,
        "reasons": reasons,
        "bindings": control.get("bindings", []),
        "active_triggers": triggers,
        "escalation_owner": owner,
    }


def assess(vendor: str, scenario: str) -> Path:
    aibom_path = AIBOM_DIR / f"{vendor}.json"
    if not aibom_path.exists():
        raise SystemExit(f"Missing AIBOM {aibom_path}. Run: python3 -m practice.tprm seed")
    observed_path = OBSERVED_DIR / f"{vendor}.json"
    if not observed_path.exists():
        seed()
    aibom = _load_json(aibom_path)
    observed = _apply_scenario(_load_json(observed_path), scenario)
    controls = {c["id"]: c for c in _controls()}

    results: list[dict] = []
    results.append(_eval_inventory(aibom, controls["CTRL-TPRM-INVENTORY-001"]))
    results.append(_eval_notrain(aibom, observed, controls["CTRL-TPRM-NOTRAIN-001"]))
    results.append(_eval_model_change(aibom, observed, controls["CTRL-TPRM-MODEL-CHANGE-001"]))
    results.append(_eval_hallucination(aibom, observed, controls["CTRL-TPRM-HALLUCINATION-001"]))
    results.append(_eval_escalation(aibom, observed, controls["CTRL-TPRM-ESCALATION-001"], results))

    # Deployment recommendation
    hard_fails = [r for r in results if r["verdict"] != "pass" and r["control_id"] != "CTRL-TPRM-ESCALATION-001"]
    # Escalation control pass with active triggers still means pause/reassess
    triggers = results[-1].get("active_triggers") or []
    if any(r["control_id"] == "CTRL-TPRM-NOTRAIN-001" and r["verdict"] != "pass" for r in results):
        decision = "decline_or_offboard"
    elif triggers:
        decision = "pause_and_reassess"
    elif hard_fails:
        decision = "approve_with_conditions"
    else:
        decision = "approve"

    residual = {
        "hallucination": observed.get("hallucination_rate"),
        "autonomy_level": observed.get("autonomy_level") or aibom.get("autonomy_level"),
        "modalities": observed.get("modalities"),
        "accepted_if": "draft_only with human send-gate" if decision != "decline_or_offboard" else None,
    }

    packet = {
        "packet_id": _sha({"v": vendor, "s": scenario, "r": results})[:16],
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "vendor_id": vendor,
        "scenario": scenario,
        "aibom_ref": str(aibom_path.relative_to(ROOT)),
        "observed": observed,
        "evaluations": results,
        "decision": decision,
        "escalation": {
            "owner": (aibom.get("owners") or {}).get("escalation"),
            "triggers": triggers,
            "actions": ["reopen_tprm", "notify_business_owner", "consider_kill_switch"] if triggers else [],
        },
        "residual_risk": residual,
        "dependency_graph_snapshot": {
            "nodes": [
                {"id": f"vendor:{vendor}", "type": "vendor"},
                {"id": f"model:{observed.get('model_name')}@{observed.get('model_version')}", "type": "model"},
                {"id": f"provider:{observed.get('provider')}", "type": "provider"},
                *[
                    {"id": f"modality:{m}", "type": "modality"}
                    for m in observed.get("modalities", [])
                ],
                *[
                    {"id": f"connector:{c.get('name')}", "type": "connector"}
                    for c in observed.get("connectors", []) or []
                ],
            ],
            "edges": [
                {"source": f"vendor:{vendor}", "target": f"model:{observed.get('model_name')}@{observed.get('model_version')}", "type": "uses"},
                {"source": f"model:{observed.get('model_name')}@{observed.get('model_version')}", "target": f"provider:{observed.get('provider')}", "type": "hosted_by"},
            ],
        },
        "job_relevance": {
            "plaid": "Third-Party Ecosystem Risk engineered as continuous packets, not annual sheets",
            "zscaler": "Vendor AI security narrative: data path, model swap, modality, kill switch",
        },
        "custody": {"hash_chain": _sha(results), "generator": "practice.tprm"},
    }

    PACKET_DIR.mkdir(parents=True, exist_ok=True)
    out = PACKET_DIR / f"{vendor}-{scenario}-{packet['packet_id']}.json"
    out.write_text(json.dumps(packet, indent=2) + "\n")
    print(json.dumps({"decision": decision, "triggers": triggers, "packet": str(out), "verdicts": {r['control_id']: r['verdict'] for r in results}}, indent=2))
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="AI TPRM vendor risk packet harness")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed")
    a = sub.add_parser("assess")
    a.add_argument("--vendor", default="acme-copilot")
    a.add_argument("--scenario", default="baseline", choices=sorted(SCENARIOS))
    args = parser.parse_args(argv)
    if args.cmd == "seed":
        seed()
    elif args.cmd == "assess":
        assess(args.vendor, args.scenario)
    else:
        raise SystemExit(args.cmd)


if __name__ == "__main__":
    main()
