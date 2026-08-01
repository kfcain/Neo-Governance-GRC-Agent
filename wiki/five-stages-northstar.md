# Five-stages Northstar scenario

End-to-end walkthrough of the Sourceline Academy five-stage quiz with **real files and hashes**.

Path: `scenarios/five-stages-northstar/`

```bash
cd scenarios/five-stages-northstar && python3 run_scenario.py
```

## Stages → correct answers → artifacts

1. **Metric** — `strong_factors/ACTIVE`; 0.99; Identity → `stage1-control/CTRL-IAM-MFA-001.yaml`
2. **Runtime identity** — GitHub OIDC + PutObject-only → `oidc_ccm_role.tf` + `ccm-okta-mfa.yml` + collector
3. **Change gate** — plan JSON + OPA + Checkov → `s3_public.rego` + `terraform-change-gate.yml`
4. **Continuous report** — control board + evidence sha256 → `out/stage4/control_board.json`
5. **Agent gate** — graph + tool OPA + eval + human env → `agent.yaml` + `agent_tools.rego` + `agent-promote.yml`

Full narrative: `scenarios/five-stages-northstar/README.md`.

Related: [[capability-boards]] · [[continuous-controls-monitoring]] · [[controls-as-code]] · [[evidence-as-telemetry]] · [[eval-gates-as-controls]] · [[meridian-adapter]]
