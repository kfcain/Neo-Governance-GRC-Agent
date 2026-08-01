"""
Minimal Meridian Constitutional Runtime Contract adapter for the AI×GRC lab.

Seven hooks (from meridian/kernel/docs/RUNTIME_CONTRACT.md):
  1. agent_identity
  2. action_envelope
  3. cost_attribution
  4. approval_hook
  5. audit_emission
  6. sanction_controls
  7. budget_gate

Backends:
  - stub  (default): local JSONL state under practice/meridian_adapter/state/
  - live: optional Meridian kernel imports when MERIDIAN_KERNEL_PATH is set
            and economy ledger exists (run meridian/kernel/quickstart.py --init-only)
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

ADAPTER_ROOT = Path(__file__).resolve().parent
LAB_ROOT = ADAPTER_ROOT.parents[1]
STATE_DIR = ADAPTER_ROOT / "state"
DEFAULT_ORG = "ai-grc-lab"
DEFAULT_RUNTIME_ID = "ai_grc_lab_gateway"
SUPPORTED_HOOKS = [
    "agent_identity",
    "action_envelope",
    "cost_attribution",
    "approval_hook",
    "audit_emission",
    "sanction_controls",
    "budget_gate",
]


@dataclass
class ActionEnvelope:
    agent_id: str
    action_type: str
    resource: str
    estimated_cost_usd: float = 0.0
    session_id: str | None = None
    modality: str = "text"
    autonomy_level: str = "draft_only"
    trace_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _append_jsonl(path: Path, obj: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, sort_keys=True) + "\n")


class StubBackend:
    """Local teaching backend implementing the 7 hooks without Meridian deps."""

    def __init__(self, state_dir: Path = STATE_DIR):
        self.state_dir = state_dir
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.agents_path = self.state_dir / "agents.json"
        self.audit_path = self.state_dir / "audit.jsonl"
        self.meter_path = self.state_dir / "metering.jsonl"
        self.sanctions_path = self.state_dir / "sanctions.json"
        self.budget_path = self.state_dir / "budgets.json"
        if not self.agents_path.exists():
            self.agents_path.write_text(json.dumps({"agents": {}}, indent=2))
        if not self.sanctions_path.exists():
            self.sanctions_path.write_text(json.dumps({"restrictions": {}}, indent=2))
        if not self.budget_path.exists():
            self.budget_path.write_text(
                json.dumps(
                    {
                        "default_max_per_run_usd": 0.50,
                        "agents": {
                            "lab_agent": {"max_per_run_usd": 0.50, "spent_usd": 0.0},
                            "compliance_reviewer": {"max_per_run_usd": 0.50, "spent_usd": 0.0},
                            "vendor_review_bot": {"max_per_run_usd": 0.10, "spent_usd": 0.0},
                        },
                    },
                    indent=2,
                )
            )

    def ensure_identity(self, agent_id: str, *, org_id: str, metadata: dict | None = None) -> dict:
        data = json.loads(self.agents_path.read_text())
        agents = data.setdefault("agents", {})
        if agent_id not in agents:
            agents[agent_id] = {
                "id": agent_id,
                "org_id": org_id,
                "created_at": _now(),
                "runtime_id": DEFAULT_RUNTIME_ID,
                "metadata": metadata or {},
            }
            self.agents_path.write_text(json.dumps(data, indent=2))
        return agents[agent_id]

    def get_restrictions(self, agent_id: str) -> list[str]:
        data = json.loads(self.sanctions_path.read_text())
        return list(data.get("restrictions", {}).get(agent_id, []))

    def set_restrictions(self, agent_id: str, restrictions: list[str]) -> None:
        data = json.loads(self.sanctions_path.read_text())
        data.setdefault("restrictions", {})[agent_id] = restrictions
        self.sanctions_path.write_text(json.dumps(data, indent=2))

    def check_authority(self, agent_id: str, action_type: str) -> tuple[bool, str]:
        restrictions = self.get_restrictions(agent_id)
        if "execute" in restrictions:
            return False, f"sanction:execute blocks {action_type}"
        if action_type in {"tool", "http_request", "state_change"} and "tool" in restrictions:
            return False, f"sanction:tool blocks {action_type}"
        # draft_only agents may not execute state-changing tools unless explicitly allowed
        return True, "ok"

    def check_budget(self, agent_id: str, estimated_cost_usd: float) -> tuple[bool, str]:
        data = json.loads(self.budget_path.read_text())
        agent = data.get("agents", {}).get(agent_id, {})
        max_run = float(agent.get("max_per_run_usd", data.get("default_max_per_run_usd", 0.5)))
        spent = float(agent.get("spent_usd", 0.0))
        if estimated_cost_usd > max_run:
            return False, f"estimated ${estimated_cost_usd} exceeds max_per_run ${max_run}"
        if spent + estimated_cost_usd > max_run * 20:  # crude daily-ish cap for lab
            return False, "budget exhausted"
        return True, "ok"

    def record_cost(self, org_id: str, agent_id: str, resource: str, cost_usd: float, details: dict) -> str:
        event_id = f"meter_{uuid.uuid4().hex[:10]}"
        _append_jsonl(
            self.meter_path,
            {
                "id": event_id,
                "timestamp": _now(),
                "org_id": org_id,
                "agent_id": agent_id,
                "metric": resource,
                "quantity": 1,
                "unit": "calls",
                "cost_usd": cost_usd,
                "details": details,
            },
        )
        data = json.loads(self.budget_path.read_text())
        agent = data.setdefault("agents", {}).setdefault(agent_id, {"max_per_run_usd": 0.5, "spent_usd": 0.0})
        agent["spent_usd"] = float(agent.get("spent_usd", 0.0)) + float(cost_usd)
        self.budget_path.write_text(json.dumps(data, indent=2))
        return event_id

    def log_audit(self, org_id: str, agent_id: str, action: str, resource: str, outcome: str, details: dict, session_id: str | None) -> str:
        event_id = f"evt_{uuid.uuid4().hex[:10]}"
        _append_jsonl(
            self.audit_path,
            {
                "id": event_id,
                "timestamp": _now(),
                "org_id": org_id,
                "agent_id": agent_id,
                "action": action,
                "resource": resource,
                "outcome": outcome,
                "session_id": session_id,
                "details": details,
            },
        )
        return event_id


class LiveBackend:
    """Thin wrapper around Meridian kernel modules when bootstrapped."""

    def __init__(self, kernel_path: Path):
        self.kernel_path = kernel_path
        if str(kernel_path) not in sys.path:
            sys.path.insert(0, str(kernel_path))
        # Parent dirs often needed for economy imports
        parent = str(kernel_path.parent)
        if parent not in sys.path:
            sys.path.insert(0, parent)
        from authority import check_authority  # type: ignore
        from treasury import check_budget  # type: ignore
        from court import get_restrictions  # type: ignore
        from metering import record as meter_record  # type: ignore
        from audit import log_event  # type: ignore
        from agent_registry import register_agent, get_agent, load_registry  # type: ignore

        self._check_authority = check_authority
        self._check_budget = check_budget
        self._get_restrictions = get_restrictions
        self._meter_record = meter_record
        self._log_event = log_event
        self._register_agent = register_agent
        self._get_agent = get_agent
        self._load_registry = load_registry

    def ensure_identity(self, agent_id: str, *, org_id: str, metadata: dict | None = None) -> dict:
        try:
            existing = self._get_agent(agent_id, org_id=org_id)
            if existing:
                return existing
        except Exception:
            pass
        # Meridian generates IDs; for lab stability we keep the requested id in stub,
        # and for live we register by name and return the created record when possible.
        try:
            new_id = self._register_agent(
                org_id,
                name=agent_id,
                role="lab_agent",
                purpose=(metadata or {}).get("purpose", "ai-grc-lab"),
                scopes=["research", "tool", "llm"],
                runtime_binding={"runtime_id": DEFAULT_RUNTIME_ID},
            )
            return {"id": new_id, "requested_id": agent_id, "org_id": org_id}
        except Exception as exc:  # noqa: BLE001
            return {"id": agent_id, "org_id": org_id, "live_register_error": str(exc)}

    def get_restrictions(self, agent_id: str) -> list[str]:
        try:
            return list(self._get_restrictions(agent_id) or [])
        except Exception:
            return []

    def check_authority(self, agent_id: str, action_type: str) -> tuple[bool, str]:
        try:
            return self._check_authority(agent_id, action_type)
        except Exception as exc:  # noqa: BLE001
            return False, f"live_authority_error:{exc}"

    def check_budget(self, agent_id: str, estimated_cost_usd: float) -> tuple[bool, str]:
        try:
            return self._check_budget(agent_id, estimated_cost_usd)
        except Exception as exc:  # noqa: BLE001
            return False, f"live_budget_error:{exc}"

    def record_cost(self, org_id: str, agent_id: str, resource: str, cost_usd: float, details: dict) -> str:
        return self._meter_record(org_id, agent_id, resource, quantity=1, unit="calls", cost_usd=cost_usd, details=details)

    def log_audit(self, org_id: str, agent_id: str, action: str, resource: str, outcome: str, details: dict, session_id: str | None) -> str:
        return self._log_event(org_id, agent_id, action, resource=resource, outcome=outcome, details=details, session_id=session_id)


def build_backend(mode: str | None = None):
    mode = (mode or os.environ.get("MERIDIAN_ADAPTER_MODE") or "stub").lower()
    if mode == "live":
        kernel = Path(os.environ.get("MERIDIAN_KERNEL_PATH", "/agent/meridian/kernel/kernel"))
        if not kernel.exists():
            raise RuntimeError(f"MERIDIAN_KERNEL_PATH not found: {kernel}")
        return LiveBackend(kernel), "live"
    return StubBackend(), "stub"


class LabMeridianAdapter:
    """Wraps lab runtimes (tracer / AWS gateway) with the 7 contract hooks."""

    def __init__(self, org_id: str = DEFAULT_ORG, agent_id: str = "lab_agent", mode: str | None = None):
        self.org_id = org_id
        self.agent_id = agent_id
        self.backend, self.mode = build_backend(mode)
        self.session_id = f"sess_{uuid.uuid4().hex[:10]}"
        self.decisions: list[dict[str, Any]] = []
        self.identity = self.backend.ensure_identity(agent_id, org_id=org_id, metadata={"lab": "ai-grc"})
        self.decisions.append(
            {
                "hook": "agent_identity",
                "hooks_exercised": ["agent_identity"],
                "agent_id": agent_id,
                "record": self.identity,
                "at": _now(),
            }
        )

    # --- Hook 1: identity ---
    def agent_identity(self) -> dict[str, Any]:
        return {"hook": "agent_identity", "agent_id": self.agent_id, "record": self.identity, "runtime_id": DEFAULT_RUNTIME_ID}

    # --- Hook 6: sanctions (pre-session) ---
    def pre_session_check(self) -> dict[str, Any]:
        restrictions = self.backend.get_restrictions(self.agent_id)
        allowed = "execute" not in restrictions
        decision = {
            "hook": "sanction_controls",
            "allowed": allowed,
            "restrictions": restrictions,
            "reason": "ok" if allowed else "execute restricted",
            "at": _now(),
        }
        self.decisions.append(decision)
        if not allowed:
            raise RuntimeError(f"Meridian sanction_controls blocked session: {restrictions}")
        return decision

    # --- Hooks 2,4,7: envelope + approval + budget ---
    def pre_action_check(self, envelope: ActionEnvelope) -> dict[str, Any]:
        env = envelope.to_dict()
        privileged = envelope.action_type in {"tool", "http_request", "state_change", "mcp_call"}
        auth_allowed, auth_reason = (True, "skip_low_risk")
        if privileged:
            auth_allowed, auth_reason = self.backend.check_authority(self.agent_id, envelope.action_type)
        budget_allowed, budget_reason = (True, "no_cost")
        if envelope.estimated_cost_usd > 0:
            budget_allowed, budget_reason = self.backend.check_budget(self.agent_id, envelope.estimated_cost_usd)
        allowed = bool(auth_allowed and budget_allowed)
        decision = {
            "hook": "pre_action",
            "hooks_exercised": ["action_envelope", "approval_hook", "budget_gate"],
            "envelope": env,
            "allowed": allowed,
            "authority": {"allowed": auth_allowed, "reason": auth_reason},
            "budget": {"allowed": budget_allowed, "reason": budget_reason},
            "at": _now(),
        }
        self.decisions.append(decision)
        if not allowed:
            raise RuntimeError(f"Meridian pre_action blocked: auth={auth_reason} budget={budget_reason}")
        return decision

    # --- Hooks 3 + 5: cost + audit ---
    def post_action_record(
        self,
        envelope: ActionEnvelope,
        *,
        actual_cost_usd: float,
        outcome: str,
        details: dict | None = None,
    ) -> dict[str, Any]:
        details = details or {}
        meter_id = self.backend.record_cost(self.org_id, self.agent_id, envelope.resource, actual_cost_usd, details)
        audit_id = self.backend.log_audit(
            self.org_id,
            self.agent_id,
            envelope.action_type,
            envelope.resource,
            outcome,
            details,
            envelope.session_id or self.session_id,
        )
        decision = {
            "hook": "post_action",
            "hooks_exercised": ["cost_attribution", "audit_emission"],
            "meter_id": meter_id,
            "audit_id": audit_id,
            "outcome": outcome,
            "actual_cost_usd": actual_cost_usd,
            "at": _now(),
        }
        self.decisions.append(decision)
        return decision

    def evidence_pack(self) -> dict[str, Any]:
        return {
            "pack_type": "meridian_governance",
            "runtime_id": DEFAULT_RUNTIME_ID,
            "contract_hooks": SUPPORTED_HOOKS,
            "mode": self.mode,
            "org_id": self.org_id,
            "agent_id": self.agent_id,
            "session_id": self.session_id,
            "identity": self.identity,
            "decisions": self.decisions,
            "collected_at": _now(),
            "bindings": [
                {"framework": "EU-AI-Act", "refs": ["Art.12", "Art.14"]},
                {"framework": "ISO-42001", "refs": ["A.6", "A.9", "A.10"]},
                {"framework": "NIST-AI-RMF", "refs": ["GOVERN-2", "MANAGE-2", "MEASURE-2.3"]},
            ],
        }

    def adapter_proof(self) -> dict[str, Any]:
        return {
            "type": "lab_reference_adapter",
            "runtime_id": DEFAULT_RUNTIME_ID,
            "implemented_hooks": SUPPORTED_HOOKS,
            "mode": self.mode,
            "notes": "Bridges ai-grc-governance-lab tracer + AWS gateway into Meridian 7-hook contract.",
        }


def envelope_from_span(agent_id: str, span: dict[str, Any], session_id: str | None = None) -> ActionEnvelope:
    kind = span.get("kind") or span.get("name") or "unknown"
    action = kind if kind in {"llm", "tool", "retrieval", "agent", "human_override"} else "tool"
    resource = span.get("name") or span.get("attributes", {}).get("tool.name") or kind
    cost = 0.02 if action == "llm" else 0.01 if action == "tool" else 0.0
    return ActionEnvelope(
        agent_id=agent_id,
        action_type=action,
        resource=str(resource),
        estimated_cost_usd=cost,
        session_id=session_id,
        trace_id=span.get("trace_id"),
        metadata={"span_id": span.get("span_id")},
    )
