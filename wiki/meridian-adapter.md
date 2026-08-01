# Meridian Adapter (7 Constitutional Hooks)

Meridian ([mapleleaflatte03/meridian](https://github.com/mapleleaflatte03/meridian)) **governs** agents; this lab **assures** them. The adapter sits on the boundary.

Cloned locally for this run at `/agent/meridian` (not a Cursor environment attach — public clone).

## The 7 hooks → lab mapping

| # | Hook | Lab wiring |
|---|---|---|
| 1 | Agent identity | Stable `agent_id` in tracer/gateway body |
| 2 | Action envelope | Built per span / tool (`ActionEnvelope`) |
| 3 | Cost attribution | Stub metering JSONL / Meridian `metering.record` |
| 4 | Approval hook | `check_authority` before `tool` actions |
| 5 | Audit emission | Governance decisions → `meridian_governance.json` evidence |
| 6 | Sanction controls | Pre-session `execute` restriction check |
| 7 | Budget gate | Pre-action cost vs max_per_run |

## Commands

```bash
# Offline stub (default) — $0
cd /agent/ai-grc-governance-lab
PYTHONPATH=. python3 -m practice.meridian_adapter hooks
PYTHONPATH=. python3 -m practice.meridian_adapter proof
PYTHONPATH=. python3 -m practice.meridian_adapter govern-tracer --scenario happy
PYTHONPATH=. python3 -m practice.meridian_adapter demo-sanction

# Same via tracer flag
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario happy --governed

# Optional live kernel (after meridian quickstart)
export MERIDIAN_KERNEL_PATH=/agent/meridian/kernel/kernel
export MERIDIAN_ADAPTER_MODE=live
# Note: demo treasury may have negative runway — budget gate can deny; stub is for learning
```

## AWS gateway

`terraform/lambda/gateway/meridian_hooks.py` is **self-contained** (zipped with `handler.py`). Set `MERIDIAN_GOVERN=1` (default in Terraform). Send `"force_sanction_execute": true` in the POST body to demo a 403 block.

## Evidence / GRC

Governance packs bind to EU AI Act Arts. 12/14, ISO 42001 A.6/A.9/A.10, NIST AI RMF GOVERN/MANAGE/MEASURE — same [[evidence-as-telemetry]] pattern as CCM packs.

## Register with Meridian (optional)

```bash
cd /agent/meridian/kernel/kernel
python3 runtime_adapter.py register \
  --id ai_grc_lab_gateway \
  --label "AI GRC Lab Gateway" \
  --type hosted \
  --protocols "custom,MCP" \
  --identity_mode api_key
```

Then point adapter proof notes at this lab module.

## Related

[[agent-tracing-as-evidence]] · [[tprm-ai-governance]] · [[aws-lab-environment]] · [[eval-gates-as-controls]]
