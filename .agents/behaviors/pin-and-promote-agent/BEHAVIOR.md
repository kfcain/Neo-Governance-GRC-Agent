# Behavior: pin-and-promote agent releases

name: pin-and-promote-agent
description: >-
  Production must run an explicit AgentRelease version and git SHA. Creating
  versions is cheap; promoting the pin requires OPA, eval, and human gates.

## Intended behavior

Callers pass `{ agent_id, version }` (or equivalent), never bare "latest".
New drafts/versions can exist without traffic. Promotion updates the pin only
after attestation (config hashes + git commit) and dual approval for prod.
Rollback re-pins the previous version.

## Positive signals

- Gateway/session metadata includes `agent_version` and `git_commit`
- Attestation bundle present before promote
- Eval report `result=pass` under thresholds
- Progress/handoff file updated when long-running agents pause

## Negative signals

- Prod traffic on unpinned / floating latest
- Prompt or tool_graph changed via Doc/Slack without git
- Promote without hashed agent.yaml + tool_graph + policy + eval

## Lab binding

- Stage 5 `agent.yaml` `spec.promote.pin_policy: explicit`
- `workflows/agent-promote.yml`
- Wiki: [[agent-sdlc-best-practices]]
