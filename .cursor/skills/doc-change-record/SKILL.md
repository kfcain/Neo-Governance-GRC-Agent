---
name: doc-change-record
description: >-
  Open, update, and close structured documentation/system change records so
  every material change cites scope IDs, requirement IDs, file hashes, and
  document versions. Use whenever policies, procedures, standards, IaC, or
  compliance package artifacts change.
---

# Document / system change records

A change record is the unit of proof that **system reality** and **documented claims** moved together.

## When to activate

- Any material change to policies, procedures, standards, package JSON, or system fixtures
- User says "document this change", "open a CHG", or "align docs with the system"
- CI fails on alignment / missing change coverage
- Preparing an assessor evidence pack for a specific delta

## Change record shape (minimum)

```json
{
  "id": "CHG-YYYY-MM-DD-NNN",
  "title": "short imperative title",
  "status": "proposed | in-progress | closed | rejected",
  "openedAt": "ISO-8601",
  "closedAt": null,
  "changeType": "policy | procedure | standard | scope-add | scope-modify | control-implementation | scg-setting | significant-change | maintenance | assessment",
  "scopeIds": ["AST-...", "PLT-..."],
  "requirementIds": ["AC-2", "POLICY-ACCESS", "SDR-CSO-FRR"],
  "systemChanges": [{"path": "...", "summary": "...", "beforeHash": null, "afterHash": "..."}],
  "documentChanges": [{"artifact": "policy|procedure|standard|sdr|scg|cpo|other", "path": "...", "summary": "...", "beforeVersion": "...", "afterVersion": "..."}],
  "rationale": "why this satisfies the cited requirements",
  "customerRiskIfNotDone": "what breaks for customers/auditors if skipped",
  "evidence": [{"kind": "config|policy|test|git-diff|other", "location": "...", "sha256": "...", "capturedAt": "..."}]
}
```

Store under `changes/records/CHG-....json`. Rebuild `changes/ledger.json` after create/close.

## Operating loop

```text
1. Detect material change (or user request)
2. Create record with status in-progress  →  tools/cr26_docctl.py new-change ...
3. Edit system paths AND document paths in the same work session
4. Update hashes / versions on the record
5. Run validate
6. Set status closed + closedAt when aligned
7. Commit; put commit SHA on the record when available
```

## If `tools/cr26_docctl.py` exists

```bash
python tools/cr26_docctl.py new-change \
  --title "..." \
  --change-type maintenance \
  --scope-id AST-... \
  --requirement AC-2 \
  --system-path fixtures/system/... \
  --doc-path policies/... \
  --rationale "..."

python tools/cr26_docctl.py refresh
python tools/cr26_docctl.py validate
```

## If the tool does not exist yet

1. Create `changes/records/` and write the JSON by hand from the template above.
2. Compute SHA-256 of each evidence file.
3. Add a CI job that fails when `fixtures/**` or `policies/**` change without a new/updated open record.

## Status rules

| Status | Tip-of-tree hash check | Meaning |
|--------|------------------------|---------|
| proposed / in-progress | Must match current files | Work in flight |
| closed | Point-in-time only | Historical evidence; do not rewrite |
| rejected | Point-in-time only | Abandoned with reason in notes |

## Agent checklist

- [ ] Change record ID allocated
- [ ] Scope IDs resolve in inventory
- [ ] Requirement IDs cited (control, policy, FRR, KSI, or internal)
- [ ] At least one system path and one document path (unless pure doc typo)
- [ ] Rationale and customer/auditor risk stated
- [ ] Validate passes before "done"

## Do not

- Close a record while SCG/standard defaults disagree with fixtures
- Leave an open divergence without an open record (CI must fail)
- Put secrets in change records
