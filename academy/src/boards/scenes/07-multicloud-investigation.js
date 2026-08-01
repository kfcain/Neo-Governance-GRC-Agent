import { box, note, text, bindArrow, resetBoard, zoomToFit, id } from "../helpers.js";

/**
 * Multi-cloud detection → AI investigation → normalized evidence → decision.
 * Same spine across AWS, Azure, GCP — different product names, one assurance contract.
 */
export function buildMulticloudInvestigation(editor) {
  resetBoard(editor);
  editor.createShapes([
    text("t1", 40, 20, "Multi-cloud tracking — detectors → AI investigation agents → one evidence contract", "xl"),
    text(
      "t2",
      40,
      70,
      "Normalize on risk · confidence · ATT&CK/technique · resources · recommended actions · custody hash. Cloud brands are adapters.",
      "s",
    ),

    // Cloud columns — detectors
    box("aws-d", 60, 140, 280, 130, "AWS detectors\nGuardDuty · Security Hub\nInspector · Macie · CloudTrail\nVPC Flow / DNS", "orange"),
    box("az-d", 400, 140, 280, 130, "Azure detectors\nDefender for Cloud / XDR\nSentinel · Entra ID Protection\nActivity / diagnostic logs", "blue"),
    box("gcp-d", 740, 140, 280, 130, "GCP detectors\nSecurity Command Center\nChronicle · Cloud Armor\nAudit / VPC Flow logs", "green"),

    // AI investigation layer
    box("aws-ai", 60, 320, 280, 100, "AWS AI investigation\nGuardDuty Investigation Agent\n(trigger prompt · MCP)\nCRIS cross-Region inference", "orange"),
    box("az-ai", 400, 320, 280, 100, "Azure AI investigation\nSecurity Copilot / agents\non Defender+Sentinel graph\n(plug-in & MCP patterns)", "blue"),
    box("gcp-ai", 740, 320, 280, 100, "GCP AI investigation\nSCC / Chronicle AI assists\ninvestigative agents on\nfindings + logs", "green"),

    // Normalized bus
    box(
      "norm",
      60,
      470,
      960,
      90,
      "Normalized investigation bus (your product)\nfinding_id · cloud · account/project/sub · risk · confidence · techniques[] · resources[] · actions[] · model/vendor · residency_note · evidence_hash",
      "violet",
    ),

    // Downstream
    box("siem", 60, 610, 220, 80, "SIEM / SOAR\nenriched ticket\nauto-close policy", "grey"),
    box("fab", 320, 610, 220, 80, "Evidence fabric\npack + bindings\nIR / CCM controls", "light-green"),
    box("tprm", 580, 610, 220, 80, "AI TPRM packet\ncloud AI feature\nin AIBOM registry", "yellow"),
    box("dec", 840, 610, 180, 80, "Decision\ncontain · escalate\nSIR / human IR", "red"),

    note("n1", 1080, 140, "Track coverage KPI:\n% of Sev≥High findings\nwith completed investigation\npack within SLA — per cloud.", "light-blue"),
    note("n2", 1080, 300, "Residency control:\nCRIS / cross-region AI\nmust be documented in\ndata-flow + TPRM packet.", "orange"),
    note("n3", 1080, 460, "Do not buy three SOCs.\nBuy three adapters into\none bus + one decision\npolicy.", "green"),
    note("n4", 1080, 610, "Member vs admin authz\nmirrors org hierarchy\n(AWS GD admin model\nis the pattern).", "violet"),
  ]);

  for (const [a, b] of [
    ["aws-d", "aws-ai"],
    ["az-d", "az-ai"],
    ["gcp-d", "gcp-ai"],
    ["aws-ai", "norm"],
    ["az-ai", "norm"],
    ["gcp-ai", "norm"],
    ["norm", "siem"],
    ["norm", "fab"],
    ["norm", "tprm"],
    ["norm", "dec"],
  ]) {
    bindArrow(editor, `${a}-${b}`, id(a), id(b));
  }
  zoomToFit(editor);
}
