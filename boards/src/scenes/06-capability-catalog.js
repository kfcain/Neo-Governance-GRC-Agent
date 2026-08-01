import { box, note, text, bindArrow, resetBoard, zoomToFit, id } from "../helpers.js";

/** Capability catalog + KPI scorecard for the program owner */
export function buildCapabilityCatalog(editor) {
  resetBoard(editor);
  editor.createShapes([
    text("t1", 40, 20, "Capability catalog & exec KPIs — what you contract the platform to provide", "xl"),
    text("t2", 40, 70, "Capabilities are SLAs for assurance. Teams implement; you measure coverage and exceptions.", "s"),

    // Catalog
    box("c-ai", 60, 140, 300, 160, "AI platform capabilities\n• mandatory gateway\n• tracing + redaction default-on\n• agent registry + kill switch\n• eval harness before promote\n• AIBOM required for prod route", "light-blue"),
    box("c-tprm", 400, 140, 300, 160, "TPRM capabilities\n• AI questionnaire addendum\n• contract clause pack\n• auto-reopen on triggers\n• packet store ↔ bindings\n• named escalation owners", "orange"),
    box("c-grc", 740, 140, 300, 160, "Cloud/product GRC\n• CCM for identity/log/crypto\n• public exposure detectors\n• risk register from live fails\n• regenerable audit packages\n• custody monitoring", "green"),
    box("c-del", 1080, 140, 300, 160, "Delivery capabilities\n• signed builds + SBOM\n• PaC + IaC gates\n• deploy attestations\n• break-glass dual-control\n• AI eval in pipeline", "yellow"),

    // KPI scorecard
    text("tk", 60, 340, "Exec scorecard (prove the program works)", "l"),
    box("k1", 60, 390, 200, 80, "Shadow AI rate ↓", "light-blue"),
    box("k2", 290, 390, 200, 80, "Gateway coverage ↑", "blue"),
    box("k3", 520, 390, 200, 80, "% controls automated ↑", "green"),
    box("k4", 750, 390, 200, 80, "Audit prep hours ↓", "violet"),
    box("k5", 980, 390, 200, 80, "MTTD control drift ↓", "orange"),
    box("k6", 60, 500, 200, 80, "Vendor reassessment\nSLA met %", "orange"),
    box("k7", 290, 500, 200, 80, "Deploy attestation\ncompleteness %", "yellow"),
    box("k8", 520, 500, 200, 80, "High AI risks\naged >30d → 0", "red"),
    box("k9", 750, 500, 200, 80, "Break-glass rate\nwithin budget", "grey"),
    box("k10", 980, 500, 200, 80, "Eval gate bypasses\n= 0", "red"),

    note("n1", 60, 620, "Weekly rhythm: risk standup →\nexceptions → TPRM triggers →\nevidence health → one automation.", "light-blue"),
    note("n2", 480, 620, "You define capabilities.\nPlatform builds them.\nGRC Eng wires detectors→packs.\nYou accept residual risk.", "green"),
    note("n3", 900, 620, "Compression: Before=TPRM/AIBOM\nRuntime=Meridian/gateway\nContinuous=CCM/traces\nAfter=evidence packs.", "violet"),
  ]);
  bindArrow(editor, "c-ai-k1", id("c-ai"), id("k1"));
  bindArrow(editor, "c-tprm-k6", id("c-tprm"), id("k6"));
  bindArrow(editor, "c-grc-k3", id("c-grc"), id("k3"));
  bindArrow(editor, "c-del-k7", id("c-del"), id("k7"));
  zoomToFit(editor);
}
