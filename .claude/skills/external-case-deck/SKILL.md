---
name: external-case-deck
description: Turns project or repo content (case work files, analyses, triage notes, findings) into a short, minimalist slide deck for an EXTERNAL audience that makes the team's train of thought visible. Works in four approved stages (ghost deck → slide spec → build → visual QA), with takeaway titles, a supporting visual on almost every slide, captions on every chart or diagram, very little on-slide text, and details in speaker notes. Use this skill whenever the user wants to create, rebuild or improve a presentation, deck, slides, pitch or talk from a repository, case study, project files or analysis, especially for external stakeholders, clients, conferences or other product managers, even if they don't say "deck" (e.g. "turn our case into a 10-minute talk", "present our findings").
---

# External Case Deck

Build decks that an outsider understands on first viewing. The audience does not know
the project, the jargon or the files, so the deck must carry the *reasoning*, not
just the results. Every rule below serves that goal.

## Core principles

1. **The titles tell the story.** Each slide title is a full-sentence takeaway
   ("Three explanations fit the symptoms"), never a topic label ("Hypotheses").
   Reading only the titles in order must reproduce the argument.
2. **One idea per slide.** If a slide needs two takeaways, it is two slides.
3. **Show, then say.** Almost every slide has one visual that carries the idea.
   Text on the slide only supports the visual.
4. **Minimal visible text.** Max ~25 words per slide beyond the title and diagram
   labels. Everything else goes into the speaker notes.
5. **Nothing unlabelled.** Every chart, diagram or mock-up has a short heading and a
   one-line caption telling the audience what to notice.
6. **Plain language, no technical expressions.** A non-technical audience must be
   able to follow every slide. Use short sentences and everyday words: "search by
   meaning" instead of "semantic retrieval", "found 97 % of the right sources"
   instead of "recall 0.97". Keep a technical term only if the talk truly needs it,
   and then explain it in a few words the first time. Tool, file, model and code
   names belong in the speaker notes, not on the slides, unless the audience must
   remember them. See "Plain language" in `references/storytelling.md`.
7. **Original visuals only.** Logos, mascots and characters are drawn from scratch
   in the deck's colors. Never copy or imitate existing characters, brands or logos,
   even if asked to; offer an original alternative instead.

## Workflow: four stages, stop for approval after each

Do not skip ahead. Stages 1 and 2 are cheap to change; stages 3 and 4 are not.
For decks of 5 slides or fewer, Stages 1 and 2 (and the animation plan for an HTML
deck) may be shown together for one approval.
Save all output in the project's slides folder (e.g. `deliverables/slides/` or `slides/`).

### Stage 0: Read the sources
Read the relevant files in the repo. Extract: the context, the problem, the options or
hypotheses considered, the evidence used to decide, the decision, and the proof of
success. Note anything missing and ask rather than invent. Never invent numbers.
A mock-up may show an example value (e.g. a sample answer) only if it is visibly
labelled "example".

Then ask the user once, before Stage 1 (unless already clear):
- Audience and talk length (including live demo time, if any).
- **Format: "PowerPoint/PDF only, or additionally an interactive HTML deck with
  click-by-click animations?"** The HTML deck follows `references/interactive-html.md`.

### Stage 1: Ghost deck (titles only)
- Pick a storyline pattern from `references/storytelling.md` (default for incidents and
  triage cases: the *Case pattern*).
- Plan roughly **1 slide per minute** of talk time (10 min → 8–10 slides). The title slide
  counts. For talks of 5 minutes or less, the title slide may double as the problem slide,
  and live-demo minutes are subtracted before counting slides.
- Output a numbered list of takeaway titles (max ~12 words each), nothing else.
- Self-check before showing: read the titles aloud in order. Is the logic complete?
  Does each title follow from the previous one? Would a non-technical listener
  understand every title without explanation? Replace any jargon.

### Stage 2: Slide spec
Output one Markdown table:

| # | Takeaway title | Layout | Visual (type + what it shows) | On-slide text (≤ 25 words) | Visual heading + caption | Speaker notes |

- Choose layouts and visual types from `references/design-system.md`.
- Speaker notes: 60–100 words per slide (≈ 1 minute), in spoken, simple language.
  Notes carry the details, numbers and caveats.
- Mark any slide without a visual and justify it (only title, statement or closing
  slides should lack one).

### Stage 3: Build
- **Default format: native .pptx.** Read the `pptx` skill first and follow its build
  mechanics. Put the speaker notes into the notes field of each slide.
- **Interactive HTML deck (if the user chose it in Stage 0):** follow
  `references/interactive-html.md` step by step. Start from the tested engine
  `assets/html-deck-engine.html` (do not write a new engine). First present an
  animation plan per slide ("what you say → what appears on each click") and get
  approval; show single-slide previews of complex slides before building the rest.
  Build the .pptx/PDF from the same content and the same speaker notes; it stays the
  file to submit and the fallback. Never convert HTML to .pptx (fonts, SVGs and notes break).
- Apply the Northwind dark editorial design system in `references/design-system.md`
  (colors, Arial typography, slide frame, components). Before building, look at
  the rendered reference slides in `assets/reference-slides/` and match them; open
  `assets/reference-deck.pptx` when you need exact shapes. Build it as a structured
  deck with the theme object given there. Only use another style if the user asks.
- Draw all visuals as native shapes or SVG in the deck's colors. No stock photos,
  no AI-generated images, no clip art. Icons: simple line icons, one style throughout.

### Stage 4: Visual QA (always, before handing over)
1. Run `scripts/check_deck.py <deck.pptx>`. It flags slides with too many words,
   missing notes and missing slide numbers. Fix everything it flags or explain why not.
2. Render every slide: `bash scripts/render_slides.sh <deck.pptx> <out_dir>`.
3. Look at each PNG and check it against `references/qa-checklist.md`.
4. Fix, re-render, re-check until clean. Then show the user the rendered slides.
5. For an HTML deck, also run its QA in `references/interactive-html.md` (check-mode
   screenshots of final and intermediate steps) and ask the user to click through once,
   because screenshots cannot show motion. If only an HTML deck was built (no .pptx),
   `check_deck.py` cannot run: check word count, notes and page numbers by hand with
   `references/qa-checklist.md`.
6. If `render_slides.sh` cannot run (no LibreOffice), use a fallback from
   `references/interactive-html.md` › "Tools and fallbacks" instead of skipping QA.

## What to ask the user (only if not clear from context)
- Audience and talk length
- Output format (asked in Stage 0: PowerPoint/PDF only, or also interactive HTML)
- Anything confidential that must not appear (internal names, real data)

## Reference files
- `references/storytelling.md`: storyline patterns, title rules, good and bad examples. Read in Stage 1.
- `references/design-system.md`: Northwind dark editorial colors, typography, slide frame, components, layouts, visual types. Read in Stages 2 and 3.
- `assets/reference-deck.pptx` and `assets/reference-slides/`: the team's reference deck and rendered previews. Look at them in Stage 3 and compare against them in Stage 4.
- `references/qa-checklist.md`: per-slide checklist. Read in Stage 4.
- `references/interactive-html.md`: how to plan, build and check the interactive HTML deck (click steps that follow the narration, spotlight, highlights, intros, presenter features, check modes, tools and fallbacks). Read in Stage 3 when HTML was chosen.
- `assets/html-deck-engine.html`: tested, content-free HTML engine with one example per animation pattern. Copy it as the starting point for every HTML deck.
