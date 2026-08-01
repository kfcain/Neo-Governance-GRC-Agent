# Agent SDLC best practices

Copied and adapted from Anthropic’s public harness / AI-native SDLC guidance, plus GitHub stacked PRs — bound to this lab’s spine.

**asset → control → signal → evidence → framework binding → decision**

Board: [[ai-governance-engine]] · Stage 5: `scenarios/five-stages-northstar/stage5-agent-gate/`

---

## 1. Git versions the *definition*; packs version the *session*

| In git (reviewable) | Not in git |
|---|---|
| `agent.yaml` (AgentRelease + **pinned** model/version) | Per-session traces |
| `tool_graph.json`, Rego, prompts, skills, behaviors | Raw chat dumps |
| Eval suites + thresholds | Funnel routing decisions (store as packs) |
| Progress / feature-list handoff templates | Tokens, DLP hits (metrics) |

Every prod session must answer: **which git SHA + AgentRelease version ran?**  
Attestation bundles hash config files and record `git_commit` + `agent_version`.

---

## 2. Pin-and-promote (Anthropic Managed Agents pattern)

- Creating a new agent config version is cheap (branch / draft).
- **Production callers pin an explicit version** — never “latest”.
- Promoting the pin is the gated change (OPA + eval + dual human).
- Rollback = re-pin the previous version (and previous git SHA), not a heroics redeploy.

Lab shape:

```yaml
metadata:
  version: "1.4.2"          # immutable release id
spec:
  promote:
    pin_policy: explicit    # callers must pass version
    requires_attestation_bundle: true
```

---

## 3. Incremental git handoff (long-running agents)

From Anthropic’s long-running harness:

1. **Initializer** sets `init` script, feature list (JSON), progress file, first commit.
2. **Coding / task agent** does **one feature per session**, then:
   - commits with a descriptive message
   - appends `agent-progress.md` (what changed, what’s next, what’s blocked)
   - leaves mergeable (“clean”) state
3. Next session starts by reading **git log + progress + feature list** — not by re-deriving world state from chat.

Lab templates: `stage5-agent-gate/handoff/` · sandbox job writes progress into `/workspace`.

---

## 4. Generator ≠ evaluator

Separate the agent that **does** work from the agent/policy that **judges** it.

| Generator | Evaluator |
|---|---|
| Drafts, tools, loops | OPA, eval suite, HF TRACE/REDACT/TOOL-RISK, human |
| May be optimistic | Skeptical by design |

Matches our LOOP: draft → check → fix until policy + eval pass.

---

## 5. Stacked PRs for agent *releases* (not for sessions)

Use GitHub [stacked PRs](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs) when an agent (or human) ships a **dependent multi-layer** change:

```text
PR1  tool_graph / MCP allowlist     ← security
PR2  agent_tools.rego + tests       ← security
PR3  eval suite / thresholds        ← GRC / owner
PR4  agent.yaml pin + promote wiring ← dual approve
```

- Each layer is a focused review; CI + CODEOWNERS apply as if targeting `main`.
- Do **not** use stacks to store session transcripts.
- Prefer stacks when AI output would otherwise be one 1k+ LOC mega-PR.

Template: `.github/PULL_REQUEST_TEMPLATE/agent-release-stack.md`

---

## 6. Closed-loop instructions (CLAUDE.md / skills / behaviors)

When a bug class or TOOL-RISK failure appears:

1. Fix the immediate case.
2. **Update** `.agents/behaviors/`, skills, or `AGENTS.md` so the next generation cannot repeat it.
3. Add/adjust an eval that would have caught it.

Anthropic’s phrase: shift-left means closing the loop between discovery and generation instructions.

---

## 7. Hard boundaries (least agency)

- Agent identity ≠ shared user token  
- MCP only via gateway allowlist  
- Untrusted tools in OCI sandbox (egress allowlist; no docker socket)  
- Narrow agents: an alert agent that can write docs must **not** be able to deploy  
- Kill switch: revoke agent ID + gateway route + ZTNA together  

Sandbox: `sandbox/agent-job/`

---

## 8. Review still human-tiered

Anthropic runs multi-agent PR review but **humans approve** high-risk merges; risk-weighted sampling on the rest. Same here:

- Staging: eval + OPA + one reviewer  
- Prod: dual reviewers (`security-ai` + owner team) + attestation  

---

## Lab checklist (copy into PRs)

- [ ] `agent.yaml` / `tool_graph` / Rego / evals are git-tracked  
- [ ] Version pinned (no floating “latest” in prod callers)  
- [ ] Attestation includes file hashes + `git_commit`  
- [ ] Stack layers ordered: allowlist → policy → eval → pin  
- [ ] Behavior/skill updated if this PR fixes a repeatable failure class  
- [ ] Sandbox/egress story documented for any new tool  

## Related

- [[ai-governance-engine]] · [[eval-gates-as-controls]] · [[agent-tracing-as-evidence]] · [[hf-agent-trace-governance]] · [[shadow-ai-and-mcp-risk]] · [[five-stages-northstar]]

### Sources (external)

- [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)  
- [Harness design for long-running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps)  
- [How Anthropic secures its AI-native SDLC](https://claude.com/blog/how-anthropic-secures-its-ai-native-software-development-lifecycle)  
- [Managed Agents: prompt versioning and rollback](https://platform.claude.com/cookbook/managed-agents-cma-prompt-versioning-and-rollback)  
- [GitHub stacked pull requests](https://github.blog/changelog/2026-07-30-stacked-pull-requests-are-now-in-public-preview/)
