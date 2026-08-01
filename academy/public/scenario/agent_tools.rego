package agent.tools

# Tool OPA — write needs ticket; deny prod shell; EHR-adjacent reads must be traced + redacted intent

default allow = false

allow {
  input.tool == "tool.jira.search"
}

allow {
  input.tool == "tool.notes.read"
  input.trace.redaction_profile == "ehr_adjacent"
}

allow {
  input.tool == "tool.jira.create_issue"
  input.ticket_id != ""
  startswith(input.ticket_id, "CARE-")
}

deny[msg] {
  input.tool == "tool.prod_shell"
  msg := "prod shell MCP is forbidden for care-ops-assistant (Stage 5 anti-pattern)"
}

deny[msg] {
  input.tool == "tool.jira.create_issue"
  input.ticket_id == ""
  msg := "jira write requires CARE-* ticket id"
}

deny[msg] {
  input.tool == "tool.notes.read"
  input.trace.redaction_profile != "ehr_adjacent"
  msg := "notes.read requires ehr_adjacent redaction profile on the span"
}
