---
id: PROC-ACCESS-PROVISION
title: Provision workforce access
class: procedure
version: 1.0.0
status: active
owner: identity-team
approver: security-engineering
lastUpdated: 2026-08-01T00:00:00Z
nextReviewDue: 2027-08-01
sourceOfUpdate: CHG-2026-08-01-001
policyId: POL-ACCESS-001
appliesToScopeIds: [AST-IDP]
requirementIds: [AC-2]
systemPaths: [fixtures/system/identity/sso-settings.yaml]
evidenceProduced: [ticket, idp-audit-export]
---

# Provision workforce access

## Purpose

Grant least-privilege access through SSO.

## Steps

1. Requester opens a ticket with role requested and business justification.
2. Manager approves the ticket.
3. Identity operator assigns the role in the IdP (`AST-IDP`).
4. Operator confirms MFA enrollment.
5. Operator attaches IdP audit export hash to the ticket.

## Abort conditions

Stop if MFA cannot be enrolled or if the role is not in the approved catalog.
