import { createShapeId, createBindingId, toRichText } from "tldraw";

/** @param {string} suffix */
export function id(suffix) {
  return createShapeId(suffix);
}

export function box(suffix, x, y, w, h, label, color = "blue", geo = "rectangle") {
  return {
    id: id(suffix),
    type: "geo",
    x,
    y,
    props: {
      geo,
      w,
      h,
      color,
      fill: "semi",
      dash: "solid",
      size: "s",
      font: "sans",
      align: "middle",
      verticalAlign: "middle",
      richText: toRichText(label),
      labelColor: color,
      growY: 0,
      url: "",
      scale: 1,
    },
  };
}

export function note(suffix, x, y, label, color = "yellow") {
  return {
    id: id(suffix),
    type: "note",
    x,
    y,
    props: {
      color,
      richText: toRichText(label),
      size: "s",
      font: "sans",
      align: "start",
      verticalAlign: "start",
      fontSizeAdjustment: 0,
      url: "",
      scale: 1,
      growY: 0,
    },
  };
}

export function text(suffix, x, y, label, size = "l", color = "black") {
  return {
    id: id(suffix),
    type: "text",
    x,
    y,
    props: {
      richText: toRichText(label),
      color,
      size,
      font: "sans",
      textAlign: "start",
      autoSize: true,
      scale: 1,
      w: 400,
    },
  };
}

/**
 * Create an arrow between two shapes (by shape id objects).
 * @param {import('tldraw').Editor} editor
 * @param {string} suffix
 * @param {string} fromShapeId
 * @param {string} toShapeId
 * @param {string} color
 * @param {string} label
 */
export function bindArrow(editor, suffix, fromShapeId, toShapeId, color = "grey", label = "") {
  const arrowId = id(`arr-${suffix}`);
  editor.createShapes([
    {
      id: arrowId,
      type: "arrow",
      x: 0,
      y: 0,
      props: {
        kind: "arc",
        color,
        fill: "none",
        dash: "solid",
        size: "s",
        arrowheadStart: "none",
        arrowheadEnd: "arrow",
        font: "sans",
        start: { x: 0, y: 0 },
        end: { x: 0, y: 0 },
        bend: 0,
        text: label,
        labelColor: color,
        labelPosition: 0.5,
        scale: 1,
        elbowMidPoint: 0.5,
      },
    },
  ]);
  editor.createBindings([
    {
      id: createBindingId(),
      type: "arrow",
      fromId: arrowId,
      toId: fromShapeId,
      props: {
        terminal: "start",
        normalizedAnchor: { x: 0.5, y: 0.5 },
        isExact: false,
        isPrecise: false,
        snap: "none",
      },
    },
    {
      id: createBindingId(),
      type: "arrow",
      fromId: arrowId,
      toId: toShapeId,
      props: {
        terminal: "end",
        normalizedAnchor: { x: 0.5, y: 0.5 },
        isExact: false,
        isPrecise: false,
        snap: "none",
      },
    },
  ]);
  return arrowId;
}

export function resetBoard(editor) {
  const ids = [...editor.getCurrentPageShapeIds()];
  if (ids.length) editor.deleteShapes(ids);
}

export function zoomToFit(editor) {
  editor.zoomToFit({ animation: { duration: 0 } });
  editor.setCamera({ ...editor.getCamera(), z: Math.min(editor.getCamera().z, 1) });
}
