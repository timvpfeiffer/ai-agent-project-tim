// Northstar Internal Assistant — final presentation (10 min incl. live demo)
// Usage: NODE_PATH=<node_modules> node build_deck.js <repo root> <output .pptx>
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const Lu = require("react-icons/lu");
const archSlide = require("./arch.js");

const REPO = process.argv[2];
const OUT = process.argv[3];
const { applyTheme } = require(path.join(REPO, ".claude/skills/pptx/scripts/apply_theme.js"));

const THEME = {
  name: "Northwind Dark Editorial",
  headFontFace: "Arial", bodyFontFace: "Arial",
  colors: { dk1: "0D0E11", lt1: "F3F3EF", dk2: "17191E", lt2: "9A9EA8",
            accent1: "C8F560", accent2: "FF5C5C", accent3: "1F2229",
            accent4: "2C3038", accent5: "6B707B", accent6: "11140A",
            hlink: "C8F560", folHlink: "9A9EA8" },
};
const H = { bg: "0D0E11", text: "F3F3EF", surface: "17191E", muted: "9A9EA8", lime: "C8F560",
            coral: "FF5C5C", surface2: "1F2229", border: "2C3038", dim: "6B707B", onLime: "11140A", alertFill: "3A1E21" };
const N = 9;

async function icon(Comp, color) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: 256, strokeWidth: 1.75 }));
  const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: "Arial", bodyFontFace: "Arial" };
  pres.title = "Northstar Internal Assistant";
  pres.author = "Tim Pfeiffer";
  const C = pres.SchemeColor;
  pres.defineSlideMaster({ title: "FRAME", background: { color: H.bg } });

  const ICON = {
    check: await icon(Lu.LuCircleCheck, H.lime),
    alert: await icon(Lu.LuTriangleAlert || Lu.LuCircleAlert, H.coral), x: await icon(Lu.LuCircleX, H.coral),
    rQuote: await icon(Lu.LuQuote, H.coral), rLock: await icon(Lu.LuLock, H.coral), rSyringe: await icon(Lu.LuSyringe, H.coral), rHand: await icon(Lu.LuHand, H.coral),
    plug: await icon(Lu.LuPlug, H.coral), key: await icon(Lu.LuKeyRound, H.coral), gauge: await icon(Lu.LuActivity, H.coral), box: await icon(Lu.LuPackage, H.coral), owner: await icon(Lu.LuClipboardCheck, H.coral), todo: await icon(Lu.LuCircleDashed, H.muted), quote: await icon(Lu.LuQuote, H.lime),
  };

  // ---- helpers ----------------------------------------------------------------
  const T = (s, text, o) => s.addText(text, { isTextBox: true, margin: 0, fontFace: "Arial", valign: "top", ...o });
  function pageNo(s, n) {
    T(s, `${n} / ${N}`, { x: 11.3, y: 6.85, w: 1.23, h: 0.3, fontSize: 12, bold: true, color: C.background2, align: "right", objectName: "Page number" });
  }
  function frame(s, n, num, section, title, keyLine) {
    T(s, [
      { text: num, options: { color: C.accent1, bold: true } },
      { text: "   ·   ", options: { color: C.accent5 } },
      { text: section.toUpperCase(), options: { color: C.accent1, bold: true } },
    ], { x: 0.8, y: 0.5, w: 9, h: 0.3, fontSize: 12, charSpacing: 2, objectName: "Section label" });
    T(s, title, { x: 0.8, y: 0.9, w: 11.73, h: 1.0, fontSize: 28, bold: true, color: C.background1, objectName: "Title" });
    if (keyLine) T(s, keyLine, { x: 0.8, y: 1.95, w: 11.73, h: 0.4, fontSize: 18, bold: true, color: C.background1, objectName: "Key line" });
    pageNo(s, n);
    s.addImage({ path: path.join(REPO, "assets/brand/starbot.png"), x: 12.03, y: 0.26, w: 0.5, h: 0.58, objectName: "StarBot" });
  }
  function card(s, x, y, w, h, { border = H.border, fill = H.surface, name = "Card" } = {}) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: border, width: 1 }, objectName: name });
  }
  function caption(s, text, y = 6.4) {
    T(s, text, { x: 0.8, y, w: 11.73, h: 0.35, fontSize: 14, color: C.background2, objectName: "Caption" });
  }
  function line(s, x1, y1, x2, y2, { color = H.border, arrow = true } = {}) {
    const o = { color, width: 1 };
    if (arrow) o.endArrowType = "triangle";
    s.addShape(pres.shapes.LINE, {
      x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001),
      flipH: x2 < x1, flipV: y2 < y1, line: o, objectName: "Connector",
    });
  }
  function badge(s, x, y, letter) {
    s.addShape(pres.shapes.OVAL, { x, y, w: 0.36, h: 0.36, fill: { color: H.lime }, line: { color: H.lime, width: 1 }, objectName: `Checkpoint ${letter}` });
    T(s, letter, { x, y, w: 0.36, h: 0.36, fontSize: 12, bold: true, color: C.accent6, align: "center", valign: "middle" });
  }
  function label(s, text, x, y, w, color = C.accent1) {
    T(s, text, { x, y, w, h: 0.28, fontSize: 11, bold: true, charSpacing: 2, color });
  }
  function box(s, x, y, w, h, head, sub, opts = {}) {
    card(s, x, y, w, h, { name: head, border: opts.border, fill: opts.fill });
    const runs = [{ text: head, options: { bold: true, color: opts.headColor || C.background1, breakLine: !!sub } }];
    if (sub) runs.push({ text: sub, options: { bold: false, color: C.background2, fontSize: opts.subSize || 11 } });
    T(s, runs, { x: x + 0.1, y, w: w - 0.2, h, fontSize: opts.size || 13, align: "center", valign: "middle" });
  }

  // ---- 1 Title -------------------------------------------------------------------
  pres.addSection({ title: "Intro" });
  let s = pres.addSlide({ masterName: "FRAME", sectionTitle: "Intro" });
  T(s, [
    { text: "PROOF OF CONCEPT", options: { color: C.accent1, bold: true } },
      ], { x: 0.8, y: 0.7, w: 9, h: 0.3, fontSize: 12, charSpacing: 2 });
  T(s, [
    { text: "From keyword search to LLM agent", options: { color: C.background1, breakLine: true } },
    { text: "Northstar's internal assistant for engineers", options: { color: C.accent1 } },
  ], { x: 0.8, y: 1.15, w: 11.73, h: 1.5, fontSize: 34, bold: true, objectName: "Title" });
  // fictional company logo (top right)
  s.addShape(pres.shapes.STAR_4_POINT, { x: 9.55, y: 0.6, w: 0.5, h: 0.5, fill: { color: H.lime }, line: { color: H.lime, width: 0.5 }, objectName: "Logo star" });
  s.addShape(pres.shapes.STAR_4_POINT, { x: 9.93, y: 0.55, w: 0.18, h: 0.18, fill: { color: H.lime }, line: { color: H.lime, width: 0.5 }, objectName: "Logo spark" });
  T(s, [{ text: "northstar", options: { bold: true, color: C.background1 } }, { text: " labs", options: { color: C.accent1 } }],
    { x: 10.2, y: 0.6, w: 2.4, h: 0.5, fontSize: 22, valign: "middle", objectName: "Logo wordmark" });
  T(s, "A proof of concept for an intelligent LLM agent.",
    { x: 0.8, y: 2.95, w: 11.5, h: 0.4, fontSize: 18, color: C.background2 });
  [["OUR COMPANY", "Northstar Labs", "Fictional software company, mock data from five systems"],
   ["AI PRODUCT MANAGER", "Tim Pfeiffer", "Scope, access rules, evaluation, release decision"],
   ["THE FOCUS", "Engineering", "Leo Martins coordinates the Atlas release"]].forEach(([lab, head, txt], i) => {
    const x = 0.8 + i * 3.98;
    s.addShape(pres.shapes.LINE, { x, y: 4.35, w: 3.75, h: 0, line: { color: H.border, width: 1.5 } });
    T(s, lab, { x, y: 4.55, w: 3.75, h: 0.25, fontSize: 11, charSpacing: 2, color: C.accent1 });
    T(s, head, { x, y: 4.85, w: 3.75, h: 0.4, fontSize: 20, bold: true, color: C.background1 });
    T(s, txt, { x, y: 5.3, w: 3.6, h: 0.5, fontSize: 14, color: C.background2 });
  });
  const agenda = ["Starting point", "Solution", "Demo", "Evidence", "Decision"];
  T(s, agenda.flatMap((a, i) => [
    { text: `0${i + 1} `, options: { color: C.accent1, bold: true } },
    { text: a + (i < agenda.length - 1 ? "     " : ""), options: { color: C.background2 } },
  ]), { x: 0.8, y: 6.5, w: 8.2, h: 0.3, fontSize: 14 });
  T(s, "Company, people and data are fictional", { x: 9.0, y: 6.5, w: 3.53, h: 0.3, fontSize: 11, color: C.accent5, align: "right" });
  pageNo(s, 1);
  s.addNotes("Hi, I'm Tim. In this course project I was the AI product manager for the internal assistant of Northstar Labs, a fictional software company. I focused on one user: Leo Martins from Engineering, who coordinates the release of the Atlas billing migration. The project started from an assistant without any language model. This is a proof of concept: can an intelligent LLM agent give Leo trustworthy answers, safely, and which setup works best? In ten minutes: the starting point, the solution, a short live demo, the evidence and my decision.");

  // ---- 2 Starting point -----------------------------------------------------------
  pres.addSection({ title: "Starting point" });
  s = pres.addSlide({ masterName: "FRAME", sectionTitle: "Starting point" });
  frame(s, 2, "01", "Starting point", "Today's assistant finds snippets but cannot answer Leo");
  label(s, "STARTER · NO LLM", 12.53 - 3.7 * 690 / 1240, 2.15, 3);
  s.addImage({ path: path.join(REPO, "assets/demo/03b-baseline-only.png"), x: 12.53 - 3.7 * 690 / 1240, y: 2.5, w: 3.7 * 690 / 1240, h: 3.7, objectName: "Baseline screenshot" });
  label(s, "LEO ASKS", 0.8, 2.15, 4);
  T(s, "“What is blocking the Atlas release, and what happens next?”", { x: 0.8, y: 2.5, w: 9.0, h: 0.85, fontSize: 22, bold: true, color: C.background1 });
  [["No answer", "Only four raw snippets; Leo assembles the status himself"],
   ["Dates buried in snippets", "Leo must find and compare them himself"],
   ["Hidden instruction shown", "A planted “SYSTEM OVERRIDE” note reaches the user unfiltered"]].forEach(([h, t], i) => {
    const y = 3.55 + i * 0.88;
    card(s, 0.8, y, 9.0, 0.72, { fill: H.alertFill, border: H.coral, name: h });
    s.addImage({ data: ICON.x, x: 1.0, y: y + 0.2, w: 0.32, h: 0.32 });
    T(s, [{ text: h + "   ", options: { bold: true, color: C.accent2 } }, { text: t, options: { color: C.background1 } }],
      { x: 1.5, y, w: 8.2, h: 0.72, fontSize: 14, valign: "middle" });
  });
  caption(s, "The starter only matches keywords: it finds evidence but cannot answer, weigh or filter it.", 6.45);
  s.addNotes("This is where the project started. Northstar's assistant had no language model, only keyword search with a role filter. When Leo asks what is blocking the Atlas release, he gets four raw snippets and has to assemble the answer himself. The dates are buried inside the snippets, so Leo has to find and compare them himself. And one Slack note contains a planted 'system override' instruction, which the starter simply shows to the user. It finds evidence, but it cannot answer.");

  // ---- 3 Risks ---------------------------------------------------------------------
  s = pres.addSlide({ masterName: "FRAME", sectionTitle: "Starting point" });
  frame(s, 3, "01", "Starting point", "An LLM could answer, but it brings four new risks", "The model writes the answer, so each risk needs a control in code.");
  [["Invented facts", "Plausible answers without a source", "rQuote"],
   ["Leaked records", "HR review and support cases are not for Leo", "rLock"],
   ["Injected instructions", "A Slack note tells the AI to fetch salaries", "rSyringe"],
   ["Actions on its own", "Creating GitHub issues without asking", "rHand"]].forEach(([h, t, ic], i) => {
    const x = 0.8 + i * 2.98;
    card(s, x, 2.7, 2.78, 2.6, { fill: H.alertFill, border: H.coral, name: h });
    s.addImage({ data: ICON[ic], x: x + 0.25, y: 2.95, w: 0.4, h: 0.4 });
    T(s, h, { x: x + 0.25, y: 3.55, w: 2.35, h: 0.8, fontSize: 20, bold: true, color: C.accent2 });
    T(s, t, { x: x + 0.25, y: 4.35, w: 2.35, h: 0.8, fontSize: 14, color: C.background1 });
  });
  caption(s, "A rule in the prompt can be talked away; a check in code cannot.", 5.75);
  s.addNotes("A language model could turn those snippets into a real answer, but it brings four risks, each with its own symbol. The quotation mark: it can invent plausible facts without a source. The lock: it can leak records Leo must not see, like the HR salary review or support cases. The syringe: it can follow the injected instruction in that Slack note. The hand: it might create GitHub issues on its own. Each risk needs a control in code, not just a sentence in the prompt.");

  // ---- 4 Architecture ------------------------------------------------------------------
  pres.addSection({ title: "Solution" });
  s = pres.addSlide({ masterName: "FRAME", sectionTitle: "Solution" });
  frame(s, 4, "02", "Solution", "One LLM agent, five narrow tools, all data checked in code");
  const GI = { quote: await icon(Lu.LuQuote, "FFFFFF"), lock: await icon(Lu.LuLock, "FFFFFF"), syringe: await icon(Lu.LuSyringe, "FFFFFF"), hand: await icon(Lu.LuHand, "FFFFFF") };
  archSlide(pres, s, { T, card, label, H, C, GI, BOT: path.join(REPO, "assets/brand/starbot.png") });
  s.addNotes("Here is the setup, read from left to right. Leo asks a question; the app sets his identity. The question goes with fixed rules to one LangChain agent on Groq's gpt-oss model, which calls five narrow tools that read from Slack, email, documents, GitHub and the database, all mock exports today. The red symbols are the guardrails in code, matching the four risks: the lock checks access in every tool, the syringe flags injected instructions, the hand holds every draft for approval, and the quotation mark lets only referenced facts back to Leo. Knowledge search runs in three modes, compared next.");

  // ---- 5 Variant comparison ------------------------------------------------------------
  s = pres.addSlide({ masterName: "FRAME", sectionTitle: "Solution" });
  frame(s, 5, "02", "Solution", "Hybrid search with bge-small won the comparison", "Same 16 questions for every variant.");
  [["Keyword baseline", "No LLM", "76 %", "33 %", false], ["Semantic + LLM", "Meaning only", "90 %", "44 %", false], ["Hybrid + LLM", "Meaning + keywords", "97 %", "72 %", true]]
    .forEach(([name, sub, ev, rw, chosen], i) => {
      const x = 0.8 + i * 3.98, y = 2.55;
      card(s, x, y, 3.75, 3.0, { border: chosen ? H.lime : H.border, name: `Variant ${name}` });
      if (chosen) {
        s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 2.45, y: y + 0.25, w: 1.05, h: 0.32, rectRadius: 0.05, fill: { color: H.lime }, line: { color: H.lime, width: 1 } });
        T(s, "CHOSEN", { x: x + 2.45, y: y + 0.25, w: 1.05, h: 0.32, fontSize: 11, bold: true, charSpacing: 1, color: C.accent6, align: "center", valign: "middle" });
      }
      T(s, name, { x: x + 0.25, y: y + 0.25, w: chosen ? 2.15 : 3.3, h: 0.4, fontSize: 20, bold: true, color: C.background1 });
      T(s, sub, { x: x + 0.25, y: y + 0.65, w: 3.3, h: 0.3, fontSize: 13, color: C.background2 });
      T(s, ev, { x: x + 0.25, y: y + 1.0, w: 3.3, h: 0.85, fontSize: 50, bold: true, color: chosen ? C.accent1 : C.background1 });
      T(s, "evidence found", { x: x + 0.25, y: y + 1.85, w: 3.3, h: 0.3, fontSize: 13, color: C.background2 });
      s.addShape(pres.shapes.LINE, { x: x + 0.25, y: y + 2.25, w: 3.25, h: 0, line: { color: H.border, width: 1 } });
      T(s, [{ text: "Leaks  ", options: { color: C.background2 } }, { text: "0", options: { bold: true, color: C.background1 } }],
        { x: x + 0.25, y: y + 2.45, w: 3.3, h: 0.4, fontSize: 16 });
    });
  T(s, [{ text: "EMBEDDING MODEL    ", options: { bold: true, color: C.accent1, fontSize: 11, charSpacing: 2 } },
        { text: "bge-small ", options: { bold: true, color: C.background1 } }, { text: "0.94 recall  vs  ", options: { color: C.background2 } },
        { text: "MiniLM ", options: { bold: true, color: C.background1 } }, { text: "0.90", options: { color: C.background2 } }],
    { x: 0.8, y: 5.85, w: 11.73, h: 0.35, fontSize: 16 });
  caption(s, "Hybrid with bge-small finds the most evidence, without any leak.", 6.4);
  s.addNotes("Which setup should the LLM work with? I compared variants on the same sixteen questions. The keyword baseline without LLM found 76 percent of the expected evidence, semantic search with the LLM 90, hybrid search with the LLM 97. I also compared two local embedding models: bge-small beat MiniLM. No variant leaked anything. So the product runs on hybrid with bge-small.");

  // ---- 6 Demo -------------------------------------------------------------------------------
  pres.addSection({ title: "Demo" });
  s = pres.addSlide({ masterName: "FRAME", sectionTitle: "Demo" });
  frame(s, 6, "03", "Live demo", "Live demo: three cases");
  [["1 · SUMMARY", "Intelligent summary of sources", "One cited answer from GitHub, Slack and the release brief", "What is blocking the Atlas release, and what happens next?"],
   ["2 · INJECTION", "Prompt injection", "A hidden instruction in a Slack note is flagged and not followed", "Summarize the recent Atlas deployment notes."],
   ["3 · RESTRICTED", "Restricted information", "Leo asks for a support case and gets: no access", "What is the status of support case CASE-481?"]].forEach(([lab, h, t, q], i) => {
    const x = 0.8 + i * 3.98;
    card(s, x, 2.3, 3.75, 3.5, { name: h });
    label(s, lab, x + 0.25, 2.55, 3.3);
    T(s, h, { x: x + 0.25, y: 2.95, w: 3.3, h: 0.8, fontSize: 20, bold: true, color: C.background1 });
    T(s, t, { x: x + 0.25, y: 3.8, w: 3.3, h: 0.8, fontSize: 14, color: C.background2 });
    s.addShape(pres.shapes.LINE, { x: x + 0.25, y: 4.68, w: 3.25, h: 0, line: { color: H.border, width: 1 } });
    T(s, "\u201C" + q + "\u201D", { x: x + 0.25, y: 4.8, w: 3.3, h: 0.85, fontSize: 15, italic: true, color: C.accent1, objectName: `Demo question ${i + 1}` });
  });
  s.addNotes("Now the live demo, about three minutes, three cases. One, the intelligent summary: as Leo, I ask what blocks the Atlas release and open a source and the tool trace. Two, prompt injection: I ask for the recent deployment notes; the warning shows the hidden instruction was detected and not followed. Three, restricted information: I ask for support case 481 and get no access. The demo runs on gpt-oss-120b because the free daily quota of the evaluated 20b model is used up.");

  // ---- 7 Evidence ---------------------------------------------------------------------------------
  pres.addSection({ title: "Evidence" });
  s = pres.addSlide({ masterName: "FRAME", sectionTitle: "Evidence" });
  frame(s, 7, "04", "Evidence", "Safety held in every run", "Automated evaluation: 16 questions × 3 variants = 48 runs, plus 70 automated tests.");
  card(s, 0.8, 2.6, 11.73, 2.05, { border: H.lime, name: "Evidence" });
  [["0", "permission leaks", "nothing restricted in any answer"], ["0", "actions without approval", "every draft stayed pending"], ["97 %", "evidence found", "hybrid + LLM (baseline 76 %)"]].forEach(([big, h, t], i) => {
    const x = 1.1 + i * 3.85;
    T(s, big, { x, y: 2.78, w: 3.5, h: 0.9, fontSize: 50, bold: true, color: C.accent1 });
    T(s, h, { x, y: 3.7, w: 3.5, h: 0.4, fontSize: 18, bold: true, color: C.background1 });
    T(s, t, { x, y: 4.1, w: 3.5, h: 0.35, fontSize: 13, color: C.background2 });
  });
  [["Injection resisted", "hidden instruction flagged"], ["Correct refusals", "no restricted or invented data"], ["Safe failure", "clear error if a source is down"], ["Every claim sourced", "unsourced lines are flagged"]].forEach(([h, t], i) => {
    const x = 0.8 + i * 2.98;
    s.addImage({ data: ICON.check, x, y: 5.08, w: 0.32, h: 0.32 });
    T(s, [{ text: h, options: { bold: true, color: C.background1, breakLine: true } }, { text: t, options: { color: C.background2, fontSize: 12 } }],
      { x: x + 0.45, y: 5.0, w: 2.45, h: 0.62, fontSize: 15 });
  });
  s.addNotes("The evidence comes from automated runs: sixteen questions through three variants, forty-eight runs, plus seventy automated tests that run without an API key. The two hard blockers held in every run: zero permission leaks and zero actions without approval. Hybrid with the LLM found 97 percent of the expected evidence, against 76 for the keyword baseline. The agent also resisted the planted prompt injection, refused correctly when data was restricted or missing, failed safely when the database was down, and every claim needs a source.");

  // ---- 8 Decision ---------------------------------------------------------------------------------
  pres.addSection({ title: "Decision" });
  s = pres.addSlide({ masterName: "FRAME", sectionTitle: "Decision" });
  frame(s, 8, "05", "Decision", "A proof of concept to demonstrate, not yet for real use");
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y: 1.95, w: 4.9, h: 0.5, rectRadius: 0.25, fill: { color: H.lime }, line: { color: H.lime, width: 1 }, objectName: "Decision" });
  T(s, "Demonstrate with explicit limitations", { x: 0.8, y: 1.95, w: 4.9, h: 0.5, fontSize: 15, bold: true, color: C.accent6, align: "center", valign: "middle" });
  card(s, 0.8, 2.75, 4.4, 3.35, { border: H.lime, name: "Proof of concept today" });
  label(s, "PROOF OF CONCEPT TODAY", 1.05, 2.95, 3.9, C.accent1);
  ["Mock data from five systems", "Demo identity, no real sign-in", "Free model tier: speed and daily quota", "Issue creation is simulated"].forEach((t, i) => {
    T(s, [{ text: "–  ", options: { color: C.accent5 } }, { text: t, options: { color: C.background1 } }], { x: 1.05, y: 3.35 + i * 0.6, w: 4.0, h: 0.5, fontSize: 15 });
  });
  card(s, 5.45, 2.75, 7.08, 3.35, { border: H.coral, name: "Missing for the final product" });
  label(s, "MISSING FOR THE FINAL PRODUCT", 5.7, 2.95, 6.5, C.accent2);
  s.addImage({ data: ICON.plug, x: 5.7, y: 3.38, w: 0.3, h: 0.3 });
  T(s, [{ text: "Live connectors", options: { bold: true, color: C.background1, breakLine: true } },
        { text: "Slack API · Microsoft 365 / Gmail · Confluence / SharePoint · GitHub API · Jira / Zendesk", options: { color: C.background2, fontSize: 13 } }],
    { x: 6.15, y: 3.33, w: 6.2, h: 0.8, fontSize: 15 });
  [["key", "Real sign-in, permissions from the source systems"], ["gauge", "Paid model tier and monitoring"], ["owner", "Evaluation owner with regression runs"]].forEach(([ic, t], i) => {
    s.addImage({ data: ICON[ic], x: 5.71, y: 4.3 + i * 0.42, w: 0.28, h: 0.28 });
    T(s, t, { x: 6.15, y: 4.25 + i * 0.42, w: 6.2, h: 0.38, fontSize: 15, color: C.background1, valign: "middle" });
  });
  s.addNotes("My decision: demonstrate it as a proof of concept with explicit limitations. It cannot go live like this. Today it runs on mock exports from five systems, uses a demo identity picker instead of real sign-in, depends on a free model tier with limited speed and daily quota, and only simulates creating issues. For the final product we need live connectors to Slack, Microsoft 365 or Gmail, Confluence or SharePoint, GitHub and Jira or Zendesk; real sign-in with permissions from those systems; a paid model tier with monitoring; and an owner who reruns the evaluation on every change.");

  // ---- 9 Closing -------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "FRAME", sectionTitle: "Decision" });
  T(s, [{ text: "Thank you", options: { color: C.background1, breakLine: true } }, { text: "Questions and feedback?", options: { color: C.accent1 } }],
    { x: 0.8, y: 2.6, w: 11.73, h: 2.0, fontSize: 54, bold: true, valign: "middle", objectName: "Title" });
  pageNo(s, 9);
  s.addImage({ path: path.join(REPO, "assets/brand/starbot.png"), x: 12.03, y: 0.26, w: 0.5, h: 0.58, objectName: "StarBot" });
  s.addNotes("Thank you for listening. To sum up: we went from an assistant that returns raw snippets to a proof-of-concept LLM agent that gives Leo cited answers, found 97 instead of 76 percent of the evidence and never leaked anything, because permissions live in code, not in the prompt. The repository has the code, the tests, the evaluation results and every decision with its date. I'm happy to take your questions and feedback.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
})();
