package agent.redaction

deny[msg] {
  input.redaction.attributes_stripped == 0
  sensitive_present
  msg := "redaction did not strip sensitive attributes"
}

deny[msg] {
  some i
  attr := input.spans[i].attributes[_]
  contains_secret(attr)
  msg := sprintf("plaintext secret remains in span %v", [input.spans[i].span_id])
}

sensitive_present {
  some i, k
  k := input.pre_redaction_keys[_]
  startswith(k, "gen_ai.")
}

contains_secret(val) {
  is_string(val)
  regex.match("sk-[A-Za-z0-9]{10,}", val)
}
