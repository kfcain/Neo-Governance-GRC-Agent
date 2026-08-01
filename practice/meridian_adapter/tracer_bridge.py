"""Bridge offline agent_tracer scenarios through Meridian 7-hook governance."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from practice.agent_tracer import SCENARIOS, redact_spans, run_scenario
from practice.meridian_adapter import ActionEnvelope, LabMeridianAdapter, envelope_from_span

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "practice" / "evidence"


def govern_scenario(scenario: str, *, agent_id: str | None = None, mode: str = "stub") -> dict[str, Any]:
    if scenario not in SCENARIOS:
        raise SystemExit(f"Unknown scenario: {scenario}")
    spans = SCENARIOS[scenario]
    agent_name = agent_id or spans[0].name
    adapter = LabMeridianAdapter(agent_id=agent_name, mode=mode)
    adapter.pre_session_check()

    # Build envelopes for each span and gate privileged ones
    for span in spans:
        env = envelope_from_span(
            agent_name,
            {
                "span_id": span.span_id,
                "kind": span.kind,
                "name": span.name,
                "attributes": span.attributes,
            },
            session_id=adapter.session_id,
        )
        # missing_tool_span still has LLM/retrieval — govern what exists
        try:
            adapter.pre_action_check(env)
            adapter.post_action_record(env, actual_cost_usd=env.estimated_cost_usd, outcome="success")
        except RuntimeError as exc:
            adapter.post_action_record(
                env,
                actual_cost_usd=0.0,
                outcome="blocked",
                details={"error": str(exc)},
            )
            raise

    # Still emit standard GRC evidence pack from tracer
    pack_path = run_scenario(scenario)
    gov = adapter.evidence_pack()
    gov_path = pack_path.parent / "meridian_governance.json"
    gov_path.write_text(json.dumps(gov, indent=2))
    proof = adapter.adapter_proof()
    (pack_path.parent / "meridian_adapter_proof.json").write_text(json.dumps(proof, indent=2))
    return {
        "scenario": scenario,
        "mode": mode,
        "agent_id": agent_name,
        "evidence_pack": str(pack_path),
        "governance_pack": str(gov_path),
        "hooks_seen": sorted({h for d in adapter.decisions for h in d.get("hooks_exercised", [d.get("hook")]) if h}),
        "decision_count": len(adapter.decisions),
    }


def demo_block_sanctioned(*, mode: str = "stub") -> dict[str, Any]:
    adapter = LabMeridianAdapter(agent_id="vendor_review_bot", mode=mode)
    if hasattr(adapter.backend, "set_restrictions"):
        adapter.backend.set_restrictions("vendor_review_bot", ["execute"])
    try:
        adapter.pre_session_check()
        return {"blocked": False}
    except RuntimeError as exc:
        pack = adapter.evidence_pack()
        out = OUT_DIR / f"meridian-sanction-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
        out.mkdir(parents=True, exist_ok=True)
        path = out / "meridian_governance.json"
        path.write_text(json.dumps(pack, indent=2))
        return {"blocked": True, "error": str(exc), "governance_pack": str(path)}
