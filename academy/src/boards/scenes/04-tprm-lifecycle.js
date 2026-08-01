import { box, note, text, bindArrow, resetBoard, zoomToFit, id } from "../helpers.js";

/** TPRM lifecycle for AI vendors / models / MCP */
export function buildTprmLifecycle(editor) {
  resetBoard(editor);
  editor.createShapes([
    text("t1", 40, 20, "AI TPRM / TPM — intake → monitor → escalate → offboard", "xl"),
    text("t2", 40, 70, "Questionnaires are intake. Telemetry + evals prove reality. Model swaps reopen risk.", "s"),

    box("s1", 60, 150, 170, 90, "1. Discover\nAI in SaaS\nshadow AI scan", "grey"),
    box("s2", 270, 150, 170, 90, "2. Intake\nAI addendum\nAIBOM required", "light-blue"),
    box("s3", 480, 150, 170, 90, "3. Contract\nno-train · notify\nkill-switch SLA", "blue"),
    box("s4", 690, 150, 170, 90, "4. Approve\npilot / conditional\n/ decline", "green"),
    box("s5", 900, 150, 170, 90, "5. Monitor\ngateway · drift\nevals · packets", "violet"),
    box("s6", 1110, 150, 170, 90, "6. Offboard\nrevoke routes\ndelete/retain", "orange"),

    // Dependency graph
    box("v", 60, 320, 160, 70, "3P Vendor\nAcmeCopilot", "orange"),
    box("mod", 280, 320, 160, 70, "Model\ngpt-x@ver", "violet"),
    box("prov", 500, 320, 160, 70, "4P Provider\ninference host", "red"),
    box("mcp", 720, 320, 160, 70, "MCP / tools\nconnectors", "yellow"),
    box("modl", 940, 320, 160, 70, "Modalities\ntext/image/…", "light-blue"),

    // Triggers
    box("tr1", 60, 450, 200, 70, "Trigger: model swap", "red"),
    box("tr2", 290, 450, 200, 70, "Trigger: new MCP", "red"),
    box("tr3", 520, 450, 200, 70, "Trigger: modality↑", "red"),
    box("tr4", 750, 450, 200, 70, "Trigger: eval regress", "red"),
    box("tr5", 980, 450, 200, 70, "Trigger: training on", "red"),

    box("esc", 60, 560, 1120, 70, "Escalation path: signal → finding → TPM owner → pause_and_reassess | kill_switch | offboard   (named owner required)", "orange"),

    note("n1", 60, 670, "Decisions from lab harness:\napprove · approve_with_conditions\npause_and_reassess · decline_or_offboard", "green"),
    note("n2", 520, 670, "Hallucination is residual risk\nwhen draft-only + human gate.\nWith tools, it's action risk.", "violet"),
    note("n3", 900, 670, "ISO 42001 A.10 · AI RMF\nGOVERN6/MAP4 · AI Act Art.25\nare bindings, not separate programs.", "light-blue"),
  ]);
  for (const [a, b] of [
    ["s1", "s2"],
    ["s2", "s3"],
    ["s3", "s4"],
    ["s4", "s5"],
    ["s5", "s6"],
    ["v", "mod"],
    ["mod", "prov"],
    ["v", "mcp"],
    ["mod", "modl"],
    ["tr1", "esc"],
    ["tr5", "esc"],
  ]) {
    bindArrow(editor, `${a}-${b}`, id(a), id(b));
  }
  zoomToFit(editor);
}
