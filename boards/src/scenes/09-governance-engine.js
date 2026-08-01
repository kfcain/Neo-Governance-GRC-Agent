import { box, note, text, bindArrow, resetBoard, zoomToFit, id } from "../helpers.js";

/**
 * AI Governance Engine — same shape as a campaign engine:
 * Planning → Human sign-off → Execution (loops + graphs) → Verticals → Results → brain.
 *
 * Legend (tldraw colors):
 *   blue / light-blue = pipeline nodes
 *   light-red         = human gate
 *   orange            = frozen context (company brain + market)
 *   green             = swappable tool / skill bundles
 *   yellow            = deliverable verticals
 *   violet            = loops, routing, feedback
 */
export function buildGovernanceEngine(editor) {
  resetBoard(editor);
  const shapes = [
    text("t-title", 40, 10, "OUR AI GOVERNANCE ENGINE", "xl"),
    text(
      "t-sub",
      40,
      58,
      "One risk/change idea → governed plan → human sign-off → loops+graphs → assurance verticals → results back into the brain",
      "s",
    ),

    // —— Planning spine ——
    box("s1", 40, 140, 170, 100, "1 · Trigger\nrisk · finding · new agent\nvendor · drift · ticket", "blue"),
    box("s2", 240, 140, 170, 100, "2 · Options\nremediate · accept · kill\nkeep few paths", "blue"),
    box("s3", 440, 140, 170, 100, "3 · Context pull\nbrain + market\nbefore you plan", "blue"),
    box("s4", 640, 140, 170, 100, "4 · Synthesis\nplan + control bindings\nfrontier + cheap models", "blue"),
    box("s5", 840, 140, 170, 100, "5 · Sign-off\nsecurity · GRC · owner\npromote / pause / kill", "light-red"),
    box("s6", 1040, 140, 200, 100, "6 · Execute\nloops + graphs\nrouted models · sandboxes", "violet"),

    // —— Frozen context (orange) ——
    box(
      "brain",
      440,
      280,
      220,
      130,
      "INTERNAL · gCONTROL\ncontrol graph · AIBOM\npolicies · SOPs · past packs\nagent registry · evals",
      "orange",
    ),
    box(
      "market",
      690,
      280,
      220,
      130,
      "EXTERNAL · THE MARKET\nframeworks · threats\nvendor posture · HF traces\nCSPM / XDR findings",
      "orange",
    ),

    // —— Model routing (violet) ——
    box(
      "route",
      940,
      280,
      280,
      130,
      "MODEL ROUTING\nJudgment → frontier\nGrunt (redact/hash) → cheap\nInvestigation → specialized",
      "violet",
    ),

    // —— Tool / skill bundles (green) ——
    text("t-tools", 40, 290, "SKILL BUNDLES (swap harnesses)", "m"),
    box("tool-hf", 40, 330, 160, 70, "hf_traces\npull · redact · score", "green"),
    box("tool-funnel", 220, 330, 160, 70, "funnel\nauto · random · audit", "green"),
    box("tool-opa", 40, 420, 160, 70, "OPA · Checkov\nPaC change gates", "green"),
    box("tool-mer", 220, 420, 160, 70, "Meridian / gateway\nruntime deny + spans", "green"),
    box("tool-tprm", 40, 510, 160, 70, "TPRM / AIBOM\nvendor packets", "green"),
    box("tool-sand", 220, 510, 160, 70, "sandbox job\nOCI · allowlisted MCP", "green"),

    // —— Who does what ——
    box(
      "who",
      400,
      450,
      280,
      110,
      "WHO DOES IT\nAI → volume (loops/graphs)\nHuman → taste · exceptions\nclients · high-impact calls",
      "light-red",
    ),
    box(
      "loop",
      700,
      450,
      240,
      110,
      "LOOP · one task\ndraft → check → fix\nuntil policy + eval pass",
      "violet",
    ),
    box(
      "graph",
      960,
      450,
      260,
      110,
      "GRAPH · many parts\nstage map: identity → PaC\n→ CCM → agent promote",
      "violet",
    ),

    // —— Deliverable verticals (yellow) ——
    text("t-vert", 40, 620, "THE VERTICALS IT SHIPS", "m"),
    box("v1", 40, 660, 150, 90, "Evidence packs\nhash · custody\nOSCAL stubs", "yellow"),
    box("v2", 210, 660, 150, 90, "Control bindings\nSOC2 · 42001\nAI RMF · AI Act", "yellow"),
    box("v3", 380, 660, 150, 90, "TPRM packets\nAIBOM · 4P\ntriggers", "yellow"),
    box("v4", 550, 660, 150, 90, "Eval / funnel\nscores · audit\nroutes", "yellow"),
    box("v5", 720, 660, 150, 90, "Investigations\nrisk · ATT&CK\nactions", "yellow"),
    box("v6", 890, 660, 150, 90, "Agent releases\nyaml · allowlist\nattestations", "yellow"),
    box("v7", 1060, 660, 160, 90, "CCM measures\nMFA% · drift\nexposure", "yellow"),

    // —— Results feedback ——
    box(
      "results",
      40,
      790,
      380,
      100,
      "RESULTS → reset the brain\nwhat passed · what failed · what was killed\nMTTD · bypasses · aged risks → 0",
      "violet",
    ),
    note(
      "n-secure",
      460,
      790,
      "Secure deploy rule:\nidentity + gateway + sandbox\n+ promote gate + traces.\nNo raw tool mesh.",
      "light-red",
    ),
    note(
      "n-legend",
      720,
      790,
      "Legend\nblue=pipeline · red=human\norange=frozen context\ngreen=tools · yellow=ship\nviolet=loops/routing",
      "grey",
    ),
  ];

  editor.createShapes(shapes);

  const pairs = [
    ["s1", "s2", "grey"],
    ["s2", "s3", "grey"],
    ["s3", "s4", "grey"],
    ["s4", "s5", "grey"],
    ["s5", "s6", "grey"],
    ["brain", "s3", "orange"],
    ["market", "s3", "orange"],
    ["s4", "route", "violet"],
    ["route", "s6", "violet"],
    ["s6", "loop", "violet"],
    ["s6", "graph", "violet"],
    ["who", "s6", "light-red"],
    ["s6", "v1", "yellow"],
    ["s6", "v4", "yellow"],
    ["s6", "v6", "yellow"],
    ["v1", "results", "violet"],
    ["v4", "results", "violet"],
    ["results", "brain", "violet"],
    ["tool-hf", "s6", "green"],
    ["tool-sand", "s6", "green"],
    ["tool-opa", "graph", "green"],
    ["tool-mer", "loop", "green"],
  ];

  for (const [a, b, color] of pairs) {
    bindArrow(editor, `${a}-${b}`, id(a), id(b), color);
  }

  zoomToFit(editor);
}
