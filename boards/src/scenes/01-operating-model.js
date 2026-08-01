import { box, note, text, bindArrow, resetBoard, zoomToFit, id } from "../helpers.js";

/** Program operating model — four planes on one spine */
export function buildOperatingModel(editor) {
  resetBoard(editor);
  const shapes = [
    text("t-title", 40, 20, "Program operating model — one spine, four planes", "xl"),
    text("t-sub", 40, 70, "You own the assurance OS. Engineering owns the pipes. Frameworks are bindings.", "s"),

    // Spine
    box("spine-asset", 80, 160, 150, 70, "Asset\nAI / vendor / system", "light-blue"),
    box("spine-control", 280, 160, 150, 70, "Control\npolicy / gate", "blue"),
    box("spine-signal", 480, 160, 150, 70, "Signal\ntrace / CCM / eval", "violet"),
    box("spine-evidence", 680, 160, 150, 70, "Evidence pack\nhash + custody", "green"),
    box("spine-bind", 880, 160, 150, 70, "Framework\nbinding", "light-green"),
    box("spine-decide", 1080, 160, 150, 70, "Decision\napprove/pause/kill", "orange"),

    // Four planes
    box("p-ai", 80, 320, 260, 120, "AI / Agent estate\nAIBOM · registry · gateway\ntraces · evals · Meridian hooks", "light-blue"),
    box("p-tprm", 380, 320, 260, 120, "TPRM / TPM\nvendor packets · 4P models\ntriggers · contracts", "orange"),
    box("p-cloud", 680, 320, 260, 120, "Product / cloud GRC\nCCM · identity · logging\nencryption · exposure", "green"),
    box("p-cicd", 980, 320, 260, 120, "Delivery system\nCI/CD attestations\nIaC · PaC · SBOM · deploy", "yellow"),

    note("n1", 80, 480, "Rule: if an acronym\ndoesn't map to the spine,\nit's not operational yet.", "light-blue"),
    note("n2", 380, 480, "Plaid-shaped: build the\nspine as a product.\nZscaler-shaped: narrate it.", "orange"),
    note("n3", 680, 480, "Assess once → bind many.\nSOC2 / ISO / 42001 /\nAI RMF / AI Act hang here.", "green"),
    note("n4", 980, 480, "Half of SaaS GRC lives\nin pipeline artifacts,\nnot binders.", "yellow"),
  ];
  editor.createShapes(shapes);
  const pairs = [
    ["spine-asset", "spine-control"],
    ["spine-control", "spine-signal"],
    ["spine-signal", "spine-evidence"],
    ["spine-evidence", "spine-bind"],
    ["spine-bind", "spine-decide"],
    ["p-ai", "spine-asset"],
    ["p-tprm", "spine-control"],
    ["p-cloud", "spine-signal"],
    ["p-cicd", "spine-evidence"],
  ];
  for (const [a, b] of pairs) {
    bindArrow(editor, `${a}-${b}`, id(a), id(b), "grey");
  }
  zoomToFit(editor);
}
