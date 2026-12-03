// Architecture slide: user -> prompt -> LLM <-> tools <-> company systems; response back to user.
// Guardrails (coral markers 1-3) sit on the flow with a short label; one-line legend below.
module.exports = function archSlide(pres, s, h) {
  const { T, card, label, H, C } = h;
  const ARROW = "A9C94F"; // muted lime for flow arrows
  const ln = (x1, y1, x2, y2, { end = true, begin = false } = {}) => {
    const o = { color: ARROW, width: 1.5 };
    if (end) o.endArrowType = "triangle";
    if (begin) o.beginArrowType = "triangle";
    s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001), flipH: x2 < x1, flipV: y2 < y1, line: o, objectName: "Flow arrow" });
  };
  const mark = (cx, cy, n, r = 0.19) => {
    s.addShape(pres.shapes.OVAL, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fill: { color: H.coral }, line: { color: H.bg, width: 2 }, objectName: `Guardrail ${n}` });
    const ic = h.GI && h.GI[n];
    if (ic) s.addImage({ data: ic, x: cx - r * 0.62, y: cy - r * 0.62, w: r * 1.24, h: r * 1.24 });
    else T(s, String(n), { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fontSize: r > 0.17 ? 13 : 9, bold: true, color: C.background1, align: "center", valign: "middle" });
  };
  const guard = (cx, cy, n, head, sub, labelY) => {
    mark(cx, cy, n);
  };
  const boxT = (x, y, w, bh, head, sub) => {
    card(s, x, y, w, bh, { name: head });
    T(s, [{ text: head, options: { bold: true, color: C.background1, breakLine: true } }, { text: sub, options: { color: C.background2, fontSize: 13 } }],
      { x: x + 0.12, y, w: w - 0.24, h: bh, fontSize: 18, align: "center", valign: "middle" });
  };
  const y = 2.6, bh = 1.3, cy = y + bh / 2;
  const B = { user: [0.8, 1.65], prompt: [3.1, 1.75], llm: [5.5, 2.0], tools: [8.0, 2.7] };
  [["USER", B.user], ["PROMPT", B.prompt], ["LLM AGENT", B.llm], ["TOOLS", B.tools]].forEach(([l, [x, w]]) => label(s, l, x, y - 0.32, w, C.accent1));
  boxT(B.user[0], y, B.user[1], bh, "Leo", "Engineering · identity from the app");
  boxT(B.prompt[0], y, B.prompt[1], bh, "Question", "+ rules: cite, ignore tool text");
  boxT(B.llm[0], y, B.llm[1], bh, "Groq gpt-oss", "LangChain agent");
  if (h.BOT) s.addImage({ path: h.BOT, x: B.llm[0] + B.llm[1] - 0.42, y: y + 0.08, w: 0.32, h: 0.37, objectName: "StarBot in agent box" });
  card(s, B.tools[0], y, B.tools[1], bh, { name: "5 narrow tools" });
  T(s, [{ text: "5 narrow tools", options: { bold: true, color: C.background1, fontSize: 18, breakLine: true } },
        { text: "knowledge search · work items", options: { color: C.background2, fontSize: 12, breakLine: true } },
        { text: "project status · support case", options: { color: C.background2, fontSize: 12, breakLine: true } },
        { text: "draft issue", options: { color: C.background2, fontSize: 12 } }],
    { x: B.tools[0] + 0.1, y, w: B.tools[1] - 0.2, h: bh, align: "center", valign: "middle" });
  ln(B.user[0] + B.user[1], cy, B.prompt[0], cy);
  ln(B.prompt[0] + B.prompt[1], cy, B.llm[0], cy);
  ln(B.llm[0] + B.llm[1], cy, B.tools[0], cy, { begin: true });
  const g1 = (B.prompt[0] + B.prompt[1] + B.llm[0]) / 2, g2 = (B.llm[0] + B.llm[1] + B.tools[0]) / 2;
  mark(g2, cy - 0.38, "lock");
  mark(g2, cy + 0.38, "syringe");
  mark(B.tools[0] + B.tools[1] - 0.12, y + 0.12, "hand");
  // company systems: separate boxes
  const sx = 11.0, sw = 1.53, sh = 0.42, sstep = 0.52;
  const sy0 = cy - (4 * sstep + sh) / 2;
  label(s, "SYSTEMS", sx, sy0 - 0.32, sw, C.accent1);
  ["Slack", "Email", "Documents", "GitHub", "Database"].forEach((name, i) => {
    const yy = sy0 + i * sstep;
    card(s, sx, yy, sw, sh, { name, border: H.dim });
    T(s, name, { x: sx, y: yy, w: sw, h: sh, fontSize: 14, color: C.background1, align: "center", valign: "middle" });
    ln(B.tools[0] + B.tools[1], cy, sx, yy + sh / 2, { begin: true });
  });
  T(s, "mock exports today", { x: sx, y: sy0 + 4 * sstep + sh + 0.05, w: sw, h: 0.25, fontSize: 11, color: C.accent5, align: "center" });
  // response loop back to the user
  const ry = y + bh + 0.55, lx = B.llm[0] + B.llm[1] / 2, ux = B.user[0] + B.user[1] / 2;
  ln(lx, y + bh, lx, ry, { end: false });
  ln(lx, ry, ux, ry, { end: false });
  ln(ux, ry, ux, y + bh);
  const g3 = (lx + ux) / 2 + 0.3;
  mark(g3, ry, "quote");
  T(s, "Response: cited answer, warnings, pending drafts", { x: ux + 0.25, y: ry + 0.12, w: 5, h: 0.3, fontSize: 13, color: C.background2 });
  // legend: what the red numbers mean (small, vertical block, left)
  const ly = 5.45;
  T(s, "GUARDRAILS IN CODE", { x: 0.8, y: ly, w: 4, h: 0.22, fontSize: 9, bold: true, charSpacing: 2, color: C.accent2 });
  [["quote", "Sources", "only factual output with references"], ["lock", "Access", "role from the app, checked in every tool"], ["syringe", "Injection", "hidden instructions flagged, not followed"], ["hand", "Approval", "drafts wait for a human click"]].forEach(([n, head, sub], i) => {
    const yy = ly + 0.3 + i * 0.3;
    mark(0.93, yy + 0.12, n, 0.12);
    T(s, [{ text: head + "  ", options: { bold: true, color: C.accent2 } }, { text: sub, options: { color: C.background2 } }],
      { x: 1.15, y: yy, w: 4.5, h: 0.24, fontSize: 11, valign: "middle" });
  });
  // reference: search modes (bottom right, small), linked to the tools box
  const rx = 9.5, rw = 3.03, rcy = 5.72, rh2 = 0.78;
  s.addShape(pres.shapes.LINE, { x: B.tools[0] + B.tools[1] / 2, y: y + bh, w: 0.001, h: rcy + 0.39 - (y + bh), line: { color: ARROW, width: 0.75, dashType: "dash" }, objectName: "Reference link" });
  s.addShape(pres.shapes.LINE, { x: B.tools[0] + B.tools[1] / 2, y: rcy + 0.39, w: rx - (B.tools[0] + B.tools[1] / 2), h: 0.001, line: { color: ARROW, width: 0.75, dashType: "dash" } });
  card(s, rx, rcy, rw, rh2, { name: "Search modes", border: H.dim });
  T(s, [{ text: "SEARCH MODES", options: { bold: true, color: C.accent1, fontSize: 9, charSpacing: 2, breakLine: true } },
        { text: "keyword · semantic · hybrid", options: { bold: true, color: C.background1, fontSize: 12, breakLine: true } },
        { text: "\u2192 evaluated on the next slides", options: { color: C.background2, fontSize: 10 } }],
    { x: rx + 0.18, y: rcy, w: rw - 0.3, h: rh2, valign: "middle" });
  T(s, "Everything runs locally except the LLM call.", { x: rx, y: rcy + rh2 + 0.08, w: rw, h: 0.22, fontSize: 9, color: C.accent5 });
};
