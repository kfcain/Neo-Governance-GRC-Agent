---
id: PROC-ACCESS-REVOKE
title: Revoke workforce access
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
evidenceProduced: [ticket, idp-audit-export, change-record]
---

# Revoke workforce access

## Purpose

Remove access promptly when no longer required.

## Steps

1. Trigger from HR offboarding, role change, or security incident ticket.
2. Disable the IdP user and revoke active sessions.
3. Remove `neo-org-admin` / `neo-priv-*` assignments.
4. Attach revocation evidence to the ticket.
5. If secure defaults or procedures changed, open or update a documentation change record.
