import { box, note, text, bindArrow, resetBoard, zoomToFit, id } from "../helpers.js";

/** Evidence fabric — persistent multi-framework compliance */
export function buildEvidenceFabric(editor) {
  resetBoard(editor);
  editor.createShapes([
    text("t1", 40, 20, "Evidence fabric — persistent, regenerable, multi-framework", "xl"),
    text("t2", 40, 70, "Assess once → comply many. Audit time regenerates packages; it doesn't scramble.", "s"),

    box("lib", 80, 150, 200, 100, "Control library\nYAML / JSON / OSCAL-ish\ntechnical controls", "blue"),
    box("det", 360, 150, 200, 100, "Detectors\nCI · CCM · gateway\nevals · Meridian", "violet"),
    box("pack", 640, 150, 200, 100, "Evidence packs\nhash · timestamp\ngenerator · custody", "green"),
    box("bind", 920, 150, 200, 100, "Bindings\nSOC2 · ISO · 42001\nAI RMF · AI Act", "light-green"),

    box("find", 360, 320, 200, 90, "Findings store\npass/fail/drift\nowner · CAPA", "orange"),
    box("dash", 640, 320, 200, 90, "Dashboards\ncontrol health\nAI · vendor · pipeline", "yellow"),
    box("audit", 920, 320, 200, 90, "Audit export\nmachine-readable\npackage on demand", "grey"),

    // Cadence strip
    box("c1", 80, 470, 160, 70, "Continuous\nCCM + gates", "green"),
    box("c2", 270, 470, 160, 70, "Weekly\nAI/vendor drift", "light-blue"),
    box("c3", 460, 470, 160, 70, "Monthly\nrisk review", "blue"),
    box("c4", 650, 470, 160, 70, "Quarterly\nTPRM deep", "orange"),
    box("c5", 840, 470, 160, 70, "Audit\nregenerate", "grey"),

    note("n1", 80, 580, "Custody breaks = findings:\nmutable vault, unsigned packs,\nshort TTL vs retention duty.", "red"),
    note("n2", 420, 580, "FedRAMP 20x mindset:\nKSIs / continuous outcomes\n> narrative screenshots.", "green"),
    note("n3", 760, 580, "One MFA fail binds to SOC2 +\nHIPAA + ISO + AI Act logging\nin the same pack.", "light-blue"),
  ]);
  for (const [a, b] of [
    ["lib", "det"],
    ["det", "pack"],
    ["pack", "bind"],
    ["det", "find"],
    ["find", "dash"],
    ["pack", "audit"],
    ["bind", "audit"],
  ]) {
    bindArrow(editor, `${a}-${b}`, id(a), id(b));
  }
  zoomToFit(editor);
}
