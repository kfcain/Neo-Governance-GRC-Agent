# Eval Gates as Controls

Evals are not only quality tools — they are **pre-deploy and continuous controls**.

## Mapping

| Eval type | Control role |
|---|---|
| Capability eval | Proves intended behavior exists |
| Regression eval | Detects control/behavior drift |
| Safety / PII leak eval | Data protection control |
| Tool-abuse / prompt-injection eval | Cybersecurity robustness (Art. 15) |
| Cost / retry budgets | Operational risk signal |

Skills to study: `eval-harness`, `agent-eval`, `agent-harness-construction`, `agents-optimize`.

## CI pattern

Fail the pipeline if safety evals regress — same as failing OPA on a public S3 bucket. Record the eval report hash in the evidence pack.
