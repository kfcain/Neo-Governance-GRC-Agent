# How to build documentation-governance skills

This note explains the skill-pack design so you can extend it for other frameworks.

## Design principles

1. **Separate generic from framework-specific.**  
   Any org can use docs-as-code + change records. FedRAMP 20x is an overlay skill, not the base.

2. **Encode the operating loop, not essay theory.**  
   Skills must list activate conditions, file paths, commands, checklists, and anti-patterns.

3. **Compose skills.**  
   Base → change record → domain skill → review. Do not put everything in one mega-skill.

4. **Point at tools.**  
   If `cr26_docctl.py` (or a future `docctl.py`) exists, the skill must call it. Skills without enforcement rot.

5. **Templates beat blank pages.**  
   Ship POL/PROC/STD examples so agents do not invent random front matter.

## How to add a new framework overlay

Copy `fedramp-20x-cr26-package` to e.g. `soc2-trust-services` or `cmmc-l2-oscal`:

1. Keep the same change-record and review skills.
2. Replace artifact table (CPO/SDR/SCG → your package types).
3. Replace rule IDs and cadence.
4. Add validator commands for that package.
5. Register the skill in `skills/README.md` and `.cursor/rules/docs-governance.mdc` globs.

## How agents learn “understanding”

Understanding comes from three layers:

| Layer | Mechanism |
|-------|-----------|
| Skills | Teach the loop and vocabulary |
| Schemas + fixtures | Constrain what “good” looks like |
| CI failures | Provide negative examples the agent must fix |

Add 2–3 failing fixtures in `tests/` or `fixtures/broken/` so agents practice repair, not only happy-path edits.

## Continuous improvement

After real doc-change sessions:

1. Note where the agent skipped a CHG or mismatched fixtures.
2. Add a bullet under Anti-patterns or Agent checklist in the relevant skill.
3. Optionally extract a learned skill via continuous-learning hooks.

## Success metrics

- % of material system PRs with a closed CHG
- Alignment CI pass rate
- Time from system change → doc update
- Assessor questions answered from `changes/ledger.json` without side email
