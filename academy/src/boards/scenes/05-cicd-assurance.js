import { box, note, text, bindArrow, resetBoard, zoomToFit, id } from "../helpers.js";

/** CI/CD assurance — software, IaC, PaC, deps, deploy provenance */
export function buildCicdAssurance(editor) {
  resetBoard(editor);
  editor.createShapes([
    text("t1", 40, 20, "CI/CD assurance capabilities — audit the artifacts, not the UI", "xl"),
    text("t2", 40, 70, "Every prod deploy must emit an attestation bundle. Break-glass is dual-control + timed.", "s"),

    // Pipeline stages
    box("src", 60, 140, 140, 80, "Source\nsigned commits\nprotected branch", "grey"),
    box("build", 230, 140, 140, 80, "Build\nreproducible\nattested", "light-blue"),
    box("test", 400, 140, 140, 80, "Test\nunit/int +\nAI evals", "blue"),
    box("sec", 570, 140, 140, 80, "Security\nSAST/SCA\nsecrets", "violet"),
    box("pac", 740, 140, 140, 80, "PaC gate\nOPA/Rego\nSentinel", "green"),
    box("iac", 910, 140, 140, 80, "IaC check\nplan vs policy\ncfn-guard", "light-green"),
    box("dep", 1080, 140, 140, 80, "Deps/SBOM\nCVE · license\nprovenance", "yellow"),
    box("ship", 1250, 140, 140, 80, "Deploy\nsigned image\nonly attested", "orange"),

    // Evidence out
    box("att", 400, 280, 520, 90, "Attestation bundle → evidence fabric\ncommit SHA · policy results · SBOM hash · approvers · ticket · eval report hash", "green"),

    // Capability definitions
    box("cap1", 60, 420, 280, 100, "Capability: Change integrity\nrequired reviews, CODEOWNERS,\nno direct-to-main", "blue"),
    box("cap2", 370, 420, 280, 100, "Capability: Policy-as-code\nmerge blocked on deny;\nexceptions ticketed", "green"),
    box("cap3", 680, 420, 280, 100, "Capability: Supply chain\nSBOM every build;\ncritical CVE aging SLA", "yellow"),
    box("cap4", 990, 420, 280, 100, "Capability: Deploy provenance\ncosign/sigstore;\nadmission only attested", "orange"),

    // Monitor KPIs
    box("k1", 60, 560, 220, 70, "% deploys with\ncomplete attestation", "green"),
    box("k2", 310, 560, 220, 70, "PaC/IaC fail trends", "light-blue"),
    box("k3", 560, 560, 220, 70, "Break-glass rate", "red"),
    box("k4", 810, 560, 220, 70, "Cloud drift vs\nlast approved IaC", "orange"),
    box("k5", 1060, 560, 220, 70, "AI promote w/o\neval gate = Sev1", "red"),

    note("n1", 60, 670, "You don't watch Actions.\nYou consume signed artifacts\nand fail closed on missing packs.", "violet"),
    note("n2", 480, 670, "IaC without PaC is documentation.\nPaC without deploy provenance\nis theater.", "orange"),
    note("n3", 900, 670, "Same spine: pipeline detector →\nevidence pack → multi-framework\nbindings (CC8 change mgmt, etc.).", "green"),
  ]);
  const stages = ["src", "build", "test", "sec", "pac", "iac", "dep", "ship"];
  for (let i = 0; i < stages.length - 1; i++) {
    bindArrow(editor, `s${i}`, id(stages[i]), id(stages[i + 1]));
  }
  bindArrow(editor, "ship-att", id("ship"), id("att"), "green");
  bindArrow(editor, "att-k1", id("att"), id("k1"), "green");
  zoomToFit(editor);
}
