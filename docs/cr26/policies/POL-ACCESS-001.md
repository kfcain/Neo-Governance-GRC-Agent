---
id: POL-ACCESS-001
title: Access Control Policy
class: policy
version: 1.0.0
status: active
owner: security-engineering
approver: ciso
lastUpdated: 2026-08-01T00:00:00Z
nextReviewDue: 2027-08-01
sourceOfUpdate: CHG-2026-08-01-001
appliesToScopeIds: [AST-IDP, AST-API]
requirementIds: [AC-2, AC-3, AC-6]
relatedProcedures: [PROC-ACCESS-PROVISION, PROC-ACCESS-REVOKE]
relatedStandards: [STD-SSO-SESSION]
---

# Access Control Policy

## Purpose

Control workforce and privileged access to Neo Governance systems.

## Scope

Applies to `AST-IDP` and applications that trust SSO, including `AST-API`.

## Policy statements

1. The organization shall require MFA for all workforce accounts.
2. Privileged roles must use named accounts; shared passwords are prohibited.
3. Access shall follow least privilege.
4. Access changes shall produce evidence retained in the evidence lake.
5. Exceptions shall be approved by the policy approver and recorded in a change record.

## Roles

| Role | Responsibility |
|------|----------------|
| Owner | Maintains this policy |
| Approver | Accepts material changes |
| Identity team | Operates IdP procedures |

## Related documents

- `PROC-ACCESS-PROVISION`
- `PROC-ACCESS-REVOKE`
- `STD-SSO-SESSION`
