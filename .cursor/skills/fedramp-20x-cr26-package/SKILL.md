---
name: fedramp-20x-cr26-package
description: >-
  Maintain FedRAMP 20x / CR26 certification package artifacts—Certification
  Package Overview (CPO), Security Decision Record (SDR), and Secure
  Configuration Guide (SCG)—aligned to Minimum Assessment Scope, KSIs, and
  system fixtures with git change evidence. Use for FedRAMP documentation
  persistence, significant changes, and assessor-ready history.
---

# FedRAMP 20x / CR26 package skill

CR26 replaces narrative SSP-centric packages with persistently maintained, machine-readable artifacts. This skill tells the agent how to operate that package without drifting from scope or system reality.

## When to activate

- User mentions FedRAMP, 20x, CR26, SDR, SCG, CPO, KSI, MAS, or VDR stale-doc risk
- Updating authorization boundary / assessment scope
- Changing admin secure defaults or identity baselines
- Preparing continuous package maintenance (CPO-CSX-CPM cadence)
- Mapping lab or product controls to FedRAMP rules / KSIs

## Read first (in repo)

1. `docs/cr26-documentation-history.md` (or `docs/cr26/docs/...` if nested)
2. `scope/inventory.json`
3. `changes/ledger.json`
4. `package/{cpo,sdr,scg}/`
5. Official schemas under `schemas/fedramp-*-2026-06-24.json` (reference)

## Activate related skills

- Always: `docs-as-code-governance`, `doc-change-record`
- If also editing org policies/procedures: `policy-procedure-lifecycle`
- Before done: `doc-alignment-review`

## Artifact duties

| Artifact | Must include | Key rule IDs |
|----------|--------------|--------------|
| Scope inventory | platforms, assets, IRs, flows, third parties | MAS-CSO-IIR, FLO, TPR |
| CPO | service ID, contacts, services, third parties, MAS refs | CPO-CSO-OVR, MTD, CPM |
| SDR | FRR implementations + KSI measures/validation/evidence | SDR-CSO-FRR, MTD, CSX-KSI, KMT |
| SCG | admin lifecycle, settings, releaseHistory | SCG-CSO-RSC, AUP, ENH-VRH, MRG |
| Metadata envelopes | version, lastUpdated, sourceOfUpdate, contentSha256 | SDR-CSO-MTD, CPO-CSO-MTD |

## Persistence cadence (CPO-CSX-CPM)

Automation is expected; humans do not re-read the whole package on the cadence.

| Class | Maintain package at least |
|-------|---------------------------|
| A | every 3 months (SHOULD) |
| B | every month (MUST) |
| C | every 2 weeks (MUST) |
| D | every week (MUST) |

Encode cadence in CI schedules + Trust Center refresh config. Every material PR still runs full alignment.

## Agent workflow for a package change

```text
1. Identify impacted scope IDs (assets/platforms/flows)
2. Open CHG with requirement IDs (FRR/KSI/controls)
3. Update fixtures/system if configuration changed
4. Update SCG settings + releaseHistory (if defaults changed)
5. Update SDR fedRampRequirements and/or keySecurityIndicators
6. Update CPO if boundary, services, contacts, or third parties changed
7. python tools/cr26_docctl.py refresh
8. python tools/cr26_docctl.py validate
9. Close CHG; commit; annotate git SHAs
```

## Scope discipline

- Package JSON may only reference IDs present in `scope/inventory.json`.
- New asset ⇒ update scope first, then CPO MAS block, then SDR/SCG.
- Removed asset ⇒ close references, open CHG type `scope-remove`, assess significant-change impact.

## KSI entries (SDR-CSX-KSI / KMT)

For each applicable KSI include:

1. Implementation measures and objectives
2. Persistent cycle (how often automation runs)
3. Verification and validation statements
4. Tests + evidence objects (path + hash or lake URI)
5. Class-appropriate metrics (B: 30d + up to 1y summaries; C: add daily series)

## SCG settings

Each setting must have:

- `scopeIds`, `operatorRole`, `secureDefault`, `securityImplication`
- `systemPath` + `configKey` pointing at a fixture or exported config
- Release history row when the default changes (`SCG-ENH-VRH`)

## Significant change signal

If boundary, authn/authz model, cryptography, or customer-facing admin defaults change, mark `changeType: significant-change` and cite relevant FRR/SCN rules. Do not hide significant changes inside typo CHGs.

## Commands

```bash
pip install -r requirements.txt
python tools/cr26_docctl.py new-change --title "..." --scope-id AST-... --requirement SDR-CSO-FRR
python tools/cr26_docctl.py refresh
python tools/cr26_docctl.py validate
python tools/cr26_docctl.py hash-manifest
python -m unittest discover -s tests -v
```

## Assessor handoff

Point assessors to:

1. `changes/ledger.json`
2. `git log -p -- scope package changes fixtures/system`
3. `evidence/package-manifest.json`
4. `rendered/*.md` (human view; JSON is source of truth)

## Anti-patterns

- Prose SSP paragraphs without JSON SDR entries
- SCG defaults that do not match fixtures
- KSI claims without evidence paths
- Updating SDR without a CHG
- Treating marketplace terminology rename as optional after CR26 effective dates
