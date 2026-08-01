# CR26 Documentation History Model

## Purpose

This repository shows how to manage FedRAMP **Consolidated Rules for 2026 (CR26)** package documentation — especially:

- **CPO** — Certification Package Overview
- **SDR** — Security Decision Record
- **SCG** — Secure Configuration Guide

in a **git-history** manner. The model keeps documentation **aligned to scope** (platforms, assets, information resources, flows) and produces **automated evidence** that system changes and document changes stay tied to requirements.

## Why this model

CR26 expects the certification package to stay current through automation as the system changes (`CPO-CSX-CPM`). An out-of-date SDR entry is treated as a vulnerability signal (`VDR-CSO-DET`). Narrative Word SSPs do not provide:

1. Machine-readable decisions (SDR JSON)
2. Scope-bound content (only in-boundary assets/platforms)
3. Immutable history of what changed, why, and which rules were affected

Git + structured change records solve all three.

## Directory map

| Path | Role |
|------|------|
| `scope/inventory.json` | Authoritative Minimum Assessment Scope (MAS) inventory |
| `package/cpo/` | Certification Package Overview (JSON) |
| `package/sdr/` | Security Decision Record (JSON) |
| `package/scg/` | Secure Configuration Guide (JSON + release history) |
| `package/metadata/` | Version / lastUpdated / sourceOfUpdate + content SHA-256 (SDR-CSO-MTD / CPO-CSO-MTD) |
| `fixtures/system/` | System configuration fixtures representing live posture |
| `changes/records/` | One change record per material change |
| `changes/ledger.json` | Tip-of-tree index of change records |
| `rendered/` | Human-readable views generated from JSON |
| `schemas/` | Local schemas + pinned FedRAMP official schemas |
| `tools/cr26_docctl.py` | Validate / refresh / new-change / hash-manifest |
| `evidence/` | Package-wide hash manifests for assessors |

## Operating loop (automated persistence)

```text
1. Change system fixture or scope inventory
2. Open change record  (tools/cr26_docctl.py new-change ...)
3. Update SDR / SCG / CPO content for the same scope IDs and requirement IDs
4. Refresh metadata + renders
5. Close change record when hashes align
6. Commit — git is the immutable audit trail
7. CI runs validate + tests; fails if scope/docs/system diverge
```

## Invariants enforced by CI

1. Every scope ID is unique; asset `systemPaths` exist.
2. CPO / SDR / SCG may only reference scope IDs that exist in the inventory.
3. Every SCG secure default equals the value in its linked system fixture.
4. Every system path in scope is covered by at least one non-rejected change record.
5. Package metadata `contentSha256` matches file bytes.
6. Evidence hashes in **open** change records match tip-of-tree file bytes. **Closed** records keep point-in-time hashes (plus `afterHash`); git history is the immutable trail.
7. SCG/system divergence without an open change record fails the build.

## Requirement coverage (examples)

| Rule ID | How this repo satisfies it |
|---------|----------------------------|
| `SDR-CSO-FRR` | Machine + human SDR with implementation, verification, validation |
| `SDR-CSO-MTD` | Metadata envelopes: version, lastUpdated, sourceOfUpdate |
| `SDR-CSX-KSI` / `KMT` | KSI entries with persistent cycles and 30-day metric summaries |
| `SCG-CSO-RSC` / `AUP` | Admin lifecycle + security settings + how-to-obtain |
| `SCG-ENH-VRH` / `MRG` | `releaseHistory` + machine-readable SCG JSON |
| `CPO-CSO-OVR` / `MTD` | CPO JSON + metadata |
| `CPO-CSX-CPM` | CI on every material change; Class B monthly Trust Center cadence documented |
| `MAS-CSO-IIR` / `FLO` / `TPR` | Scope inventory + CPO `minimumAssessmentScope` |

## Commands

```bash
pip install -r requirements.txt
python tools/cr26_docctl.py validate
python tools/cr26_docctl.py refresh
python tools/cr26_docctl.py hash-manifest
python tools/cr26_docctl.py new-change --title "..." --system-path fixtures/system/... --doc-path package/scg/scg.json --requirement SCG-ENH-VRH --scope-id AST-IDP
python -m unittest discover -s tests -v
```

## Assessors: how to read history

1. Start at `changes/ledger.json`.
2. Open each `changes/records/CHG-*.json` for requirement IDs, scope IDs, system hashes, and document versions.
3. Use `git log -p -- scope package changes fixtures/system` for the immutable diff trail.
4. Confirm `evidence/package-manifest.json` hashes match the tree under review.
5. Read `rendered/*.md` for human review; treat JSON as source of truth.

## Lab note

This is a **reference implementation / lab package** for Neo Governance GRC documentation practice. It is not a submitted FedRAMP certification package. Replace example.com URLs, contacts, and inheritance claims with production values before any real submission.

## Agent skills

Reusable Cursor/Claude skills for this model (and for any org docs-as-code program) live in [`skills/`](../skills/) and are mirrored to [`.cursor/skills/`](../.cursor/skills/).

| Skill | Use |
|-------|-----|
| `docs-as-code-governance` | Base model for any org |
| `doc-change-record` | Open/close CHG evidence |
| `policy-procedure-lifecycle` | Policies, procedures, standards |
| `fedramp-20x-cr26-package` | CPO / SDR / SCG / KSI |
| `doc-alignment-review` | Pre-merge gate |

See [`skills/HOW-TO-EXTEND.md`](../skills/HOW-TO-EXTEND.md) to add SOC 2 / CMMC / ISO overlays.

