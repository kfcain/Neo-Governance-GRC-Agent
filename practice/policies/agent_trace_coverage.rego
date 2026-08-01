package agent.trace

# Span coverage: production agents must emit agent/llm/tool/retrieval kinds.
deny[msg] {
  required := {"agent", "llm", "tool", "retrieval"}
  incoming := {k | k := input.spans[_].kind}
  missing := required - incoming
  count(missing) > 0
  msg := sprintf("missing span kinds: %v", [missing])
}
