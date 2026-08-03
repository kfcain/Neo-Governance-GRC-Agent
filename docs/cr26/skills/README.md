# Documentation governance skill pack

Skills that teach agents (and humans) how to manage documentation changes with the same discipline as code: **scope → change record → document update → evidence → CI**.

## Why skills

A one-off CR26 lab is not enough. Orgs need agents that:

1. Know **when** a documentation change is required
2. Know **what** to update (policy, procedure, standard, package artifact)
3. Know **how** to prove alignment (hashes, requirement IDs, owners, review dates)
4. Specialize for **FedRAMP 20x / CR26** without breaking the generic model

Skills encode that operating knowledge so every session follows the same loop.

## Skill layers

```text
                    ┌─────────────────────────────┐
                    │  doc-alignment-review       │  gate before merge
                    └──────────────▲──────────────┘
                                   │
         ┌─────────────────────────┼─────────────────────────┐
         │                         │                         │
┌────────┴────────┐    ┌───────────┴──────────┐    ┌─────────┴──────────┐
│ policy-procedure│    │ fedramp-20x-cr26-    │    │ (future: SOC2/ISO/ │
│ -lifecycle      │    │ package              │    │  CMMC overlays)    │
└────────▲────────┘    └───────────▲──────────┘    └─────────▲──────────┘
         │                         │                         │
         └─────────────┬───────────┴─────────────┬───────────┘
                       │                         │
              ┌────────┴────────┐       ┌────────┴────────┐
              │ doc-change-     │       │ docs-as-code-   │
              │ record          │       │ governance      │
              └─────────────────┘       └─────────────────┘
```

| Skill | Audience | Job |
|-------|----------|-----|
| `docs-as-code-governance` | Any org | Explain the model; choose layout; set invariants |
| `doc-change-record` | Any org | Open/close change records for any material doc or system change |
| `policy-procedure-lifecycle` | Any org | Author and update policies, procedures, standards |
| `fedramp-20x-cr26-package` | FedRAMP 20x / CR26 | Maintain CPO, SDR, SCG against scope and KSIs |
| `doc-alignment-review` | Any org | Pre-merge review: scope, requirements, evidence, freshness |

## Install

### Cursor (project)

Copy this folder to `.cursor/skills/` in the target repo:

```bash
mkdir -p .cursor/skills
cp -R skills/* .cursor/skills/
```

### Claude Code (project)

```bash
mkdir -p .claude/skills
cp -R skills/* .claude/skills/
```

### With the CR26 package tree

This package includes starter `policies/`, `procedures/`, and `standards/` plus `package/`, `scope/`, and `tools/cr26_docctl.py`. If a target repo includes those paths, the FedRAMP skill calls those tools. If not, the generic skills still apply to `policies/`, `procedures/`, and `standards/`.

## Agent operating rule

When the user asks to change a system, control, policy, or procedure:

1. Load `docs-as-code-governance` for the model.
2. Load `doc-change-record` and open a change record **before** editing docs.
3. Load the domain skill (`policy-procedure-lifecycle` or `fedramp-20x-cr26-package`).
4. Load `doc-alignment-review` before declaring done.

Do not write narrative-only Word artifacts as the source of truth. Prefer machine-readable JSON/YAML plus generated Markdown.
