import { box, note, text, bindArrow, resetBoard, zoomToFit, id } from "../helpers.js";

/**
 * How agents are tracked and used against network, ZTNA, CSPM, and DLP —
 * both as consumers of those signals and as subjects those planes govern.
 */
export function buildAgentsControlPlanes(editor) {
  resetBoard(editor);
  editor.createShapes([
    text("t1", 40, 20, "Agents × network · ZTNA · CSPM · DLP — feed them, and constrain them", "xl"),
    text(
      "t2",
      40,
      70,
      "Two directions: (A) control planes emit signals agents investigate. (B) control planes gate what agents may see, send, or change.",
      "s",
    ),

    // Center: agent runtime
    box(
      "agent",
      480,
      280,
      260,
      120,
      "Agent runtime\ngateway · MCP tools\ntraces · authority\nbudget / Meridian",
      "violet",
    ),

    // Four planes around
    box(
      "net",
      60,
      140,
      320,
      140,
      "Network / NGFW / SSE\nAWS NWFW · Azure FW · GCP Armor\nZscaler / Palo / Cloudflare SSE\n\nUSE: flow/DNS/URL as investigation context\nGATE: egress allowlists for tool calls",
      "grey",
    ),
    box(
      "ztna",
      860,
      140,
      320,
      140,
      "ZTNA / identity edge\nVerified Access · Entra PA · IAP\nZscaler ZPA / similar\n\nUSE: who accessed what (device posture)\nGATE: agent never bypasses ZTNA to prod",
      "blue",
    ),
    box(
      "cspm",
      60,
      460,
      320,
      140,
      "CSPM / CNAPP\nSecurity Hub · Defender for Cloud\nSCC · Wiz / Orca / Prisma\n\nUSE: misconfig + exposure as finding scope\nGATE: agents can't 'fix' by mutating IaC\nwithout PaC + change ticket",
      "green",
    ),
    box(
      "dlp",
      860,
      460,
      320,
      140,
      "DLP / DSPM\nMacie · Purview · GCP SDP\nZscaler / Nightfall / Forcepoint\n\nUSE: sensitive-data events in packs\nGATE: redact prompts/tool args/egress\nbefore model or 3P MCP sees them",
      "orange",
    ),

    // Tracking strip
    box(
      "track",
      420,
      140,
      380,
      100,
      "Track every agent action against planes\nspan: tool · destination · ZTNA session\nDLP disposition · CSPM resource ID",
      "light-blue",
    ),
    box(
      "use",
      420,
      460,
      380,
      100,
      "Use pattern\nCSPM/GD finding → investigate agent\n→ DLP confirms data class → ZTNA/net\nlimits blast radius → evidence pack",
      "yellow",
    ),

    // Product examples row
    text("tex", 60, 640, "Representative stack map (adapters, not endorsements)", "l"),
    box("ex-aws", 60, 690, 280, 90, "AWS\nGD Investigation · Verified Access\nSecurity Hub · Macie · NWFW", "orange"),
    box("ex-az", 370, 690, 280, 90, "Azure\nDefender+Copilot · Entra PA\nPurview DLP · Azure Firewall", "blue"),
    box("ex-gcp", 680, 690, 280, 90, "GCP\nSCC/Chronicle AI · IAP\nSensitive Data Protection · Armor", "green"),
    box("ex-zt", 990, 690, 190, 90, "SSE / ZTNA\nZscaler ZIA/ZPA\n+ CASB/DLP", "violet"),

    note("n1", 60, 810, "Shadow AI fails ZTNA+DLP:\nif the path isn't on the\nidentity edge, gateway\ncoverage KPI drops.", "red"),
    note("n2", 420, 810, "CSPM without agent use =\ninventory. Agent without\nCSPM scope = noisy IR.\nPair them in the bus.", "green"),
    note("n3", 780, 810, "DLP is dual-use:\n(1) finding source\n(2) runtime policy on\nprompts, RAG, MCP egress.", "orange"),
  ]);

  for (const [a, b, c] of [
    ["net", "agent", "grey"],
    ["ztna", "agent", "blue"],
    ["cspm", "agent", "green"],
    ["dlp", "agent", "orange"],
    ["track", "agent", "light-blue"],
    ["agent", "use", "violet"],
    ["use", "ex-aws", "grey"],
    ["use", "ex-zt", "grey"],
  ]) {
    bindArrow(editor, `${a}-${b}`, id(a), id(b), c);
  }
  zoomToFit(editor);
}
