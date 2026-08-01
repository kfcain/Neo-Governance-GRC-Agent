import { box, note, text, bindArrow, resetBoard, zoomToFit, id } from "../helpers.js";

/** AI usage & agentic telemetry — what you measure */
export function buildAiTelemetry(editor) {
  resetBoard(editor);
  editor.createShapes([
    text("t1", 40, 20, "AI usage & agentic telemetry — mandatory via gateway", "xl"),
    text("t2", 40, 70, "Collectors/policies own pass/fail. Models may draft. Every prod path emits traces.", "s"),

    // Sources
    box("inv", 60, 140, 180, 90, "Inventories\nAIBOM\nAgent registry\nData-flow map", "light-blue"),
    box("gw", 300, 140, 180, 90, "AI Gateway\nauthn/z · DLP\nmodel allowlist\nMCP allowlist", "blue"),
    box("rt", 540, 140, 180, 90, "Runtimes\nagents · tools\nRAG · Meridian\nauthority/budget", "violet"),
    box("obs", 780, 140, 180, 90, "Observability\nOTEL spans\nlake / SIEM\nredaction", "green"),
    box("m", 1020, 140, 180, 90, "Metrics store\nusage · risk\ncost · drift", "orange"),

    // Metric cards
    box("m1", 60, 300, 200, 80, "% through gateway\n(shadow AI ↓)", "light-blue"),
    box("m2", 290, 300, 200, 80, "Span completeness\nagent/llm/tool/retrieval", "blue"),
    box("m3", 520, 300, 200, 80, "Autonomy mix\ndraft vs act", "violet"),
    box("m4", 750, 300, 200, 80, "Eval trends\nhallucination/safety/PII", "green"),
    box("m5", 980, 300, 200, 80, "Model drift vs AIBOM\n+ authority denials", "orange"),

    box("m6", 60, 420, 200, 80, "Tokens / tool calls\nper agent / tenant", "grey"),
    box("m7", 290, 420, 200, 80, "Redaction / DLP hits", "grey"),
    box("m8", 520, 420, 200, 80, "Human-override rate", "grey"),
    box("m9", 750, 420, 200, 80, "Budget blocks &\nsanctions", "grey"),
    box("m10", 980, 420, 200, 80, "Incidents tagged to\nagent / vendor", "red"),

    note("n1", 60, 540, "Agnetic data collection =\ngateway logs + tool args\n(schema-hashed) + retrieval\nACL decisions — not chat dumps.", "light-blue"),
    note("n2", 420, 540, "Redact at the collector.\nPrivacy is infrastructure\n(NIST GOVERN), not an\napp hope.", "green"),
    note("n3", 780, 540, "If it isn't metered at the\ngateway, it isn't governed.\nShadow paths are findings.", "orange"),
  ]);
  for (const [a, b] of [
    ["inv", "gw"],
    ["gw", "rt"],
    ["rt", "obs"],
    ["obs", "m"],
    ["m", "m1"],
    ["m", "m5"],
  ]) {
    bindArrow(editor, `${a}-${b}`, id(a), id(b));
  }
  zoomToFit(editor);
}
