"""
Self-contained Meridian 7-hook stub for the AWS gateway Lambda.

No dependency on the full Meridian kernel or the lab package — suitable to
zip with handler.py. Mirrors practice/meridian_adapter stub semantics.
"""

from __future__ import annotations

import json
import os
import time
import uuid
from typing import Any

SUPPORTED_HOOKS = [
    "agent_identity",
    "action_envelope",
    "cost_attribution",
    "approval_hook",
    "audit_emission",
    "sanction_controls",
    "budget_gate",
]

# In-memory only inside warm Lambda; durable audit still goes to CW/S3 via handler.
_STATE: dict[str, Any] = {
    "restrictions": {},
    "spent": {},
}


def _decision(hook: str, **kwargs) -> dict[str, Any]:
    return {"hook": hook, "at": time.time(), **kwargs}


def govern_invocation(body: dict[str, Any]) -> dict[str, Any]:
    """Run pre-session + pre/post action hooks for gateway invocation body."""
    if os.environ.get("MERIDIAN_GOVERN", "1") not in {"1", "true", "TRUE", "yes"}:
        return {"enabled": False}

    agent_id = body.get("agent_name") or "lab_agent"
    decisions: list[dict[str, Any]] = []

    # Hook 1 — identity
    decisions.append(_decision("agent_identity", agent_id=agent_id, runtime_id="ai_grc_lab_gateway"))

    # Hook 6 — sanctions
    restrictions = list(_STATE["restrictions"].get(agent_id, []))
    if body.get("force_sanction_execute"):
        restrictions = ["execute"]
        _STATE["restrictions"][agent_id] = restrictions
    if "execute" in restrictions:
        decisions.append(_decision("sanction_controls", allowed=False, restrictions=restrictions))
        return {
            "enabled": True,
            "allowed": False,
            "reason": "execute restricted",
            "decisions": decisions,
            "implemented_hooks": SUPPORTED_HOOKS,
        }
    decisions.append(_decision("sanction_controls", allowed=True, restrictions=restrictions))

    def gate(action_type: str, resource: str, cost: float) -> None:
        envelope = {
            "agent_id": agent_id,
            "action_type": action_type,
            "resource": resource,
            "estimated_cost_usd": cost,
        }
        # Hook 2 envelope recorded
        decisions.append(_decision("action_envelope", envelope=envelope))
        # Hook 4 approval
        if action_type == "tool" and "tool" in restrictions:
            decisions.append(_decision("approval_hook", allowed=False, reason="tool sanctioned"))
            raise PermissionError("tool sanctioned")
        decisions.append(_decision("approval_hook", allowed=True, reason="ok"))
        # Hook 7 budget
        spent = float(_STATE["spent"].get(agent_id, 0.0))
        max_run = 0.5
        if cost > max_run or spent + cost > max_run * 20:
            decisions.append(_decision("budget_gate", allowed=False, reason="budget"))
            raise PermissionError("budget blocked")
        decisions.append(_decision("budget_gate", allowed=True, reason="ok"))
        _STATE["spent"][agent_id] = spent + cost
        # Hook 3 + 5
        decisions.append(
            _decision(
                "cost_attribution",
                meter_id=f"meter_{uuid.uuid4().hex[:8]}",
                cost_usd=cost,
                resource=resource,
            )
        )
        decisions.append(
            _decision(
                "audit_emission",
                audit_id=f"evt_{uuid.uuid4().hex[:8]}",
                action=action_type,
                outcome="success",
            )
        )

    try:
        gate("llm", body.get("model", "gpt-lab"), 0.02)
        include_tool = body.get("include_tool_span", True)
        if body.get("scenario") == "missing_tool_span":
            include_tool = False
        if include_tool:
            gate("tool", body.get("tool", "fetch_aws_config"), 0.01)
    except PermissionError as exc:
        return {
            "enabled": True,
            "allowed": False,
            "reason": str(exc),
            "decisions": decisions,
            "implemented_hooks": SUPPORTED_HOOKS,
        }

    return {
        "enabled": True,
        "allowed": True,
        "reason": "ok",
        "decisions": decisions,
        "implemented_hooks": SUPPORTED_HOOKS,
        "adapter_proof": {
            "type": "lambda_stub_adapter",
            "runtime_id": "ai_grc_lab_gateway",
            "implemented_hooks": SUPPORTED_HOOKS,
        },
    }
