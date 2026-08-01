# Capability boards (tldraw)

Interactive diagrams that define the AI governance × TPRM × GRC engineering program as compositions — not slides, not a dashboard dump.

## Run

```bash
cd boards && npm install && npm run dev
# http://localhost:5177
```

Companion prose: `docs/program-operating-model.md`.

## Scenes

1. **Operating model** — spine `asset → control → signal → evidence → binding → decision` + four planes (AI estate, TPRM, cloud GRC, delivery).
2. **AI / agent telemetry** — what the gateway and collectors must emit and which KPIs prove coverage.
3. **Evidence fabric** — control library → detectors → hashed packs → multi-framework bindings + cadence.
4. **AI TPRM lifecycle** — intake→monitor→offboard, 3P/4P/MCP graph, reassessment triggers, escalation.
5. **CI/CD assurance** — IaC · PaC · SBOM · deploy attestation as detectors into the fabric.
6. **Capability catalog** — platform SLAs + exec scorecard.
7. **Multi-cloud investigation** — AWS/Azure/GCP detectors + AI investigation agents → normalized bus (GuardDuty Investigation Agent as reference).
8. **Network · ZTNA · CSPM · DLP** — agents consume those planes and are gated by them (use + constrain).
9. **Governance engine** — campaign-shaped flow: trigger → options → context (gCONTROL + market) → synthesis → human sign-off → loops/graphs → assurance verticals → results back into the brain. Secure deploy rules on-canvas.

Deep dive: [[multicloud-agents-control-planes]] · [[ai-governance-engine]].

## Lab wiring

[[practice-agent-trace-evidence]] · [[practice-tprm-vendor-packet]] · [[meridian-adapter]] · [[aws-lab-environment]] · [[ai-governance-spine]] · [[tprm-ai-governance]] · [[multicloud-agents-control-planes]]

## Why boards

Operating-model compression is hard in prose alone. Each board is one job: one spine cut. Switch scenes from the rail; pan/zoom on the canvas.
