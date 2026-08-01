# Practice: Agent Trace → Evidence

Offline harness that simulates an agent run, emits OTEL-like spans, redacts, evaluates controls, and writes a hashed evidence pack.

## Commands

```bash
cd /agent/ai-grc-governance-lab
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario happy
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario leaky_secret
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario missing_tool_span
PYTHONPATH=. python3 -m practice.agent_tracer score
```

## What you learn

- Span coverage as a control ([[controls-as-code]])
- Redaction as a privacy control
- Framework bindings via [[assess-once-comply-many]]
- How GRC Eng productizes AI governance

See also [[sourceline-bridge]] evidence pack patterns.
