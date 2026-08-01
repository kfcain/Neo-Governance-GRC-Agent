---
name: policy-procedure-lifecycle
description: >-
  Author, update, review, and retire organizational policies, procedures, and
  standards as code with owners, review cadence, control mappings, and change
  records. Use for any org managing ISMS/GRC documentation—not only FedRAMP.
---

# Policy and procedure lifecycle

Policies state intent. Procedures state execution. Standards state baselines. All three belong in git with owners and review dates.

## When to activate

- Create or update an access, logging, IR, AI, vendor, or change-management policy
- Write or revise an operating procedure (provisioning, deprovisioning, backup, promote)
- Publish secure configuration standards / baselines
- Annual (or cadence) policy review
- Map documents to SOC 2 / ISO 27001 / NIST 800-53 / internal control IDs

## Activate related skills

1. `docs-as-code-governance` — layout and invariants
2. `doc-change-record` — open CHG before edits
3. `doc-alignment-review` — before merge

## Document front matter (required)

Use YAML front matter in Markdown, or a sibling `*.meta.json`.

```yaml
id: POL-ACCESS-001
title: Access Control Policy
class: policy   # policy | procedure | standard
version: 1.2.0
status: active  # draft | active | deprecated | retired
owner: security-engineering
approver: ciso
lastUpdated: 2026-08-01T00:00:00Z
nextReviewDue: 2027-08-01
sourceOfUpdate: CHG-2026-08-01-003
appliesToScopeIds: [PLT-AWS-USE1, AST-IDP]
requirementIds: [AC-2, AC-3, AC-6]
relatedProcedures: [PROC-ACCESS-PROVISION, PROC-ACCESS-REVOKE]
relatedStandards: [STD-SSO-SESSION]
```

## Authoring rules

### Policy

- State **shall / must** requirements only.
- Do not embed click-by-click steps (those belong in procedures).
- Cite framework controls in `requirementIds`.
- Name the accountable owner and approver.

### Procedure

- Start from a policy ID.
- Use numbered steps with roles (who does what).
- Include inputs, outputs, and evidence produced (ticket, log, hash).
- Link `systemPaths` or tools used.

### Standard / baseline

- Publish concrete defaults (MFA=true, session=8h, TLS>=1.2).
- Bind each setting to a config path under `fixtures/system/` or live IaC.
- Maintain a `releaseHistory` when defaults change (same idea as SCG-ENH-VRH).

## Recommended tree

```text
policies/
  POL-ACCESS-001.md
procedures/
  PROC-ACCESS-PROVISION.md
  PROC-ACCESS-REVOKE.md
standards/
  STD-SSO-SESSION.yaml    # machine-readable defaults
  STD-SSO-SESSION.md      # human render (optional generated)
```

## Update workflow

```text
1. Open change record (doc-change-record)
2. Edit policy/procedure/standard
3. Bump version (semver: MAJOR breaking intent, MINOR new requirement, PATCH clarify)
4. Set lastUpdated + sourceOfUpdate = CHG id
5. If standard defaults changed → update fixtures/system to match
6. Refresh renders / hash manifest
7. Close change record
8. Request approval from approver role (CODEOWNERS or PR review)
```

## Review cadence

| Class | Typical cadence | CI behavior |
|-------|-----------------|-------------|
| Policy | Annual | Warn 30 days before `nextReviewDue`; fail if overdue (org choice) |
| Procedure | Annual or on process change | Same |
| Standard | On system change | Fail if fixture ≠ standard |

## Retirement

1. Set `status: deprecated` with successor ID.
2. Open CHG explaining replacement.
3. After grace period, set `status: retired` and remove active references.
4. Keep git history; do not delete closed records.

## Agent checklist

- [ ] Class correct (policy vs procedure vs standard)
- [ ] Front matter complete
- [ ] Scope IDs valid
- [ ] Requirement IDs listed
- [ ] Change record linked
- [ ] Standards match fixtures when applicable
- [ ] Approver path identified (CODEOWNERS / PR)

## Example prompts this skill should handle

- "Add an AI acceptable-use policy mapped to ISO 42001"
- "Update the access revocation procedure for SSO"
- "Tighten session idle timeout in the SSO standard and keep docs aligned"
