---
name: doc-alignment-review
description: >-
  Pre-merge review checklist that verifies documentation changes are scoped,
  requirement-traced, hash-evidenced, and consistent with system fixtures.
  Use before merging policy, procedure, standard, or FedRAMP package changes.
---

# Documentation alignment review

Run this skill before declaring a documentation or compliance-package change complete.

## When to activate

- End of any docs-as-code, policy, procedure, or CR26 package task
- User asks "is this merge-ready?" or "review the doc change"
- CI alignment job failed and needs root-cause explanation
- Assessor dry-run of a single change record

## Review procedure

### 1. Identify the change set

```bash
git status --short
git log --oneline -5
# list open or just-closed records
ls changes/records/
```

### 2. Validate mechanically

If the CR26/docs tool exists:

```bash
python tools/cr26_docctl.py validate
python -m unittest discover -s tests -v
```

If only generic docs exist, at minimum:

- Schema-validate change records
- Confirm cited paths exist
- Confirm version bumps and dates updated

### 3. Semantic checklist

Copy and fill:

```text
[ ] Change record ID: _______________
[ ] Status appropriate (closed only if fully aligned)
[ ] Scope IDs exist in inventory
[ ] Requirement IDs present and relevant
[ ] System paths listed match actual edits
[ ] Document paths listed match actual edits
[ ] Rationale explains requirement satisfaction
[ ] Customer/auditor risk if skipped is stated
[ ] Evidence hashes correct for record status rules
[ ] Policy/procedure/standard front matter bumped
[ ] Standards/SCG defaults == fixtures
[ ] Rendered docs refreshed (if generated)
[ ] No secrets in docs or CHG files
[ ] CODEOWNERS / approver path satisfied
[ ] Significant-change flagged when boundary/auth/crypto/admin defaults move
```

### 4. FedRAMP extras (if package touched)

```text
[ ] CPO MAS refs match scope inventory
[ ] SDR FRR/KSI entries updated for impacted capabilities
[ ] SCG releaseHistory row added when defaults change
[ ] Metadata contentSha256 matches file bytes
[ ] Persistence cadence / Trust Center note still accurate
```

### 5. Verdict

Report one of:

- **PASS** — ready to merge; cite CHG id and validate output
- **PASS WITH FOLLOW-UPS** — merge OK; list non-blocking debt
- **FAIL** — list blocking gaps; do not claim compliance

## Failure taxonomy (use in reports)

| Code | Meaning | Typical fix |
|------|---------|-------------|
| SCOPE_MISSING | Doc cites unknown ID | Update inventory or fix ID |
| REQ_MISSING | No requirement IDs on CHG | Add control/FRR/policy IDs |
| HASH_DRIFT | Open CHG hash ≠ tip-of-tree | Refresh evidence or revert |
| FIXTURE_MISMATCH | Standard/SCG ≠ system | Align both in same CHG |
| STALE_META | version/date/hash envelope stale | Run refresh |
| SIG_CHANGE_UNFLAGGED | Boundary-class change unmarked | Set significant-change |
| NO_CHG | Material edit without record | Open CHG |

## Output format

```markdown
## Doc alignment review

**Verdict:** PASS | PASS WITH FOLLOW-UPS | FAIL
**CHG:** CHG-...
**Validate:** PASS/FAIL

### Blocking
- ...

### Follow-ups
- ...

### Evidence
- commands run
- key paths reviewed
```

Keep the report short. Prefer actionable gaps over essay commentary.
