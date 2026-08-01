---
name: docs-as-code-governance
description: >-
  Establish and operate a git-based documentation governance model so policies,
  procedures, standards, and compliance package artifacts stay aligned to scope
  (assets, platforms, systems) with automated change evidence. Use for any org
  adopting docs-as-code, and as the base layer under FedRAMP 20x/CR26 package work.
---

# Docs-as-code governance

Treat controlled documents like production code: versioned, reviewed, scoped, and continuously verified.

## When to activate

- User asks how to manage policies, procedures, standards, or compliance docs in git/CI
- User wants documentation history that proves changes align with requirements
- Starting a new docs-as-code program (any framework: FedRAMP, SOC 2, ISO, CMMC, internal)
- Refactoring Word/SharePoint SSPs or policy PDFs into a maintainable tree

## Core model (memorize)

```text
Scope inventory  →  what exists (assets, platforms, services, data)
Controlled docs  →  what we claim (policies, procedures, package artifacts)
Change records   →  why this change, which requirements, which hashes
System fixtures  →  what is actually configured
CI validators    →  refuse merge when claims ≠ reality or scope
Git history      →  immutable audit trail
```

**One rule:** No material system or control change merges without a change record that cites scope IDs, requirement IDs, system hashes, and matching document updates.

## Recommended repository layout

Adapt names to the org; keep the roles.

```text
scope/inventory.json          # authoritative inventory
policies/                     # SHALL / MUST statements (stable)
procedures/                   # how operators execute policies
standards/                    # baselines, secure defaults, naming
package/                      # framework packages (optional; e.g. CR26 CPO/SDR/SCG)
changes/records/              # CHG-YYYY-MM-DD-NNN.json
changes/ledger.json           # tip-of-tree index
fixtures/system/              # config snapshots linked from scope
rendered/                     # generated human-readable views
schemas/                      # JSON Schema for docs + change records
tools/                        # validate / refresh / new-change
.github/workflows/            # alignment CI
```

## Document classes

| Class | Change frequency | Must cite | Example |
|-------|------------------|-----------|---------|
| Policy | Low | Control/framework IDs | Access Control Policy |
| Procedure | Medium | Policy ID + roles | User access provisioning |
| Standard / baseline | Medium–high | Procedure + system paths | SSO session defaults |
| Package artifact | High (with system) | Scope IDs + rule IDs | SDR, SCG, SoA |
| Evidence | Continuous | Control/KSI IDs | Hash manifests, logs |

## Invariants to encode in CI

1. Every referenced scope ID exists in the inventory.
2. Every controlled doc has metadata: version, lastUpdated, owner, sourceOfUpdate.
3. Open change records must match tip-of-tree file hashes.
4. Closed change records keep point-in-time hashes; do not rewrite history.
5. System fixture values must match published secure defaults / standards.
6. Stale review dates fail or warn per org cadence (e.g. annual policy review).

## Workflow for the agent

1. Read `skills/README.md` and locate existing `scope/`, `policies/`, `procedures/`, `package/`.
2. If layout is missing, propose creating it (do not invent fake compliance claims).
3. For any material edit, activate `doc-change-record` next.
4. For policies/procedures, activate `policy-procedure-lifecycle`.
5. For FedRAMP 20x package files, activate `fedramp-20x-cr26-package`.
6. Before finish, activate `doc-alignment-review`.

## Anti-patterns

- Editing a policy PDF and calling it done
- Updating system config without updating the linked standard/SCG
- Referencing assets that are not in scope inventory
- Using chat history as the audit trail instead of git + change records
- Mixing academy/tutorial prose into the controlled document tree

## Outputs expected

- Clear statement of which document classes are in scope
- Paths created or updated
- Change record ID(s)
- Validation command results
