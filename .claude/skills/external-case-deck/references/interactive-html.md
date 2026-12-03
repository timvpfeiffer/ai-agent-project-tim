# Interactive HTML deck

A browser presentation in the same design as the .pptx, where every click reveals the
next part of the story. Use it when the user chose it in Stage 0. The .pptx/PDF is
still built from the same content and notes; it is the file to submit and the fallback.

## Goal
Someone who watches the talk step by step follows the train of thought and always
knows **where to look**. Animations serve the narration; they never decorate.
- Every click shows **one new thought** (one card, one number, one icon).
- The newest element is bright; earlier ones step back (spotlight).
- When a point refers to a picture or diagram, a highlight points to the exact spot.

## Process (each step needs the user's approval)
1. **Animation plan per slide.** One table:

   | # | Slide | What you say | What appears on each click | Why it helps |

   Tie each click to a sentence in the speaker notes. Propose interactive extras
   (hover explanations, click to copy a demo question) separately so the user can say no.
2. **Preview complex slides alone** (e.g. an architecture diagram) as a one-slide deck
   and iterate with the user before building the rest.
3. **Build** from `assets/html-deck-engine.html` (copy it, keep the engine, replace the
   example slides). Keep content and speaker notes in one place (e.g. a small JSON or
   Markdown file per slide) and generate the HTML and the .pptx from it, or pull the notes
   out of the .pptx build script, so both versions always say the same.
   To preview one slide alone, open `index.html?step=k#n` or copy that `<section>` into a
   one-slide file with the same engine.
4. **QA** (see below), then ask the user to click through once.

## Engine building blocks (all in `assets/html-deck-engine.html`)
| Attribute / class | Effect |
|---|---|
| `data-step="n"` | Element appears on click n (n = 1, 2, …). Without it, the element is visible from the start. |
| `data-only="n"` | Visible only on step n (highlight frames, temporary markers). |
| `.keep` | Never dims (titles, section labels, a screenshot that highlights point into, the chosen option). |
| `data-restore` on `<section>` | On the last step everything returns to full brightness (summary slides). Leave it off when the last item must stay in focus. |
| `.hl` + `data-only` | Coral frame with a short pulse; place it over the spot in an image or diagram the speaker talks about. |
| `.flip`, `.pop`, `.slideR` with `data-step` | Card flips in · icon pops in at its place · element slides in from the right. |
| `data-type="text"` | Typewriter effect when its step is reached (questions, prompts). |
| `data-count="97" data-suffix=" %"` | Number counts up from 0 when its step is reached. |
| `.travel` + CSS `offset-path` | A glowing dot runs along a flow (question goes in, answer comes back). Trigger it in `onStep()`. |
| `#intro` element with `.intro`/`.docked` | Logo or mascot appears large in the centre and moves to its corner **only on the next click**. |
| `.question` with `data-q` | Click copies the text (handy for live demos). |
| Hidden `<div data-step="n" style="display:none">` | Reserves a click for something done in script (dot travel, intro docking). |

Presenter keys: → / Space / click = next step · ← = back · **N** speaker notes ·
**T** countdown timer (turns red in the last minute) · **F** fullscreen. A thin lime
progress line shows the position in the talk.

Things to set per deck (everything else in the engine stays unchanged):
- `TALK_SECONDS` in the script: talk length including the demo.
- `#intro`: logo or name; for longer names move it left or reduce `scale()` in `#intro.intro`
  so it stays centred and inside the slide.
- `data-notes` on each `<section>`: the speaker notes (same text as in the .pptx).
- `onStep()`: slide-specific actions (travelling dots, extra triggers).
- Icons: inline SVG line icons (one family, e.g. Lucide rendered to SVG), `currentColor`,
  inside `<span class="ico">`.

## Attention patterns that worked
- **Problem slide:** question typed in → evidence picture slides in → each problem card
  appears with a highlight frame on the matching spot in the picture.
- **Risk list:** cards flip in one by one, each with its own icon.
- **Architecture:** build the flow left to right in 2 clicks, let a dot travel through it
  and back, then pop each safeguard icon **where it acts**, highlight what it protects,
  and light up its legend line. Use the **same icon** for a risk and the safeguard that
  answers it.
- **Comparison:** cards appear one by one, numbers count up, a "CHOSEN" badge lands last,
  and the other options dim (`.keep` on the winner).
- **Evidence:** one key number per click, then the supporting checks tick off.
- **Decision:** decision first, then "today", then "missing" item by item.
- **Intro:** company logo large → moves to its corner on click; an optional mascot gets its
  own large "Meet …" moment and then sits small in the corner of later slides.

Keep motion subtle: 300–600 ms, no spinning, no flying in from the corners, no sound.

## Design rules
- Same design system as the .pptx: colors and components from `design-system.md`,
  Arial, sizes converted with **1 pt ≈ 1.389 px** on a **1333 × 750 px** stage
  (= 13.33 × 7.5 in at 100 px/in), scaled to the window.
- Icons as inline SVG (one line-icon family), images local, no web fonts: the file must
  work offline.
- Logos and mascots: original drawings in the deck's colors (see SKILL.md principle 7).
- Plain language on every slide (SKILL.md principle 6); details go to the speaker notes.

## QA
1. **Check modes** built into the engine:
   - `index.html?all#4` shows slide 4 fully built, without animation.
   - `index.html?step=3#4` shows slide 4 at click 3 (spotlight and highlights visible).
2. **Screenshots** with headless Chrome or Chromium, e.g.
   `"<chrome>" --headless=new --disable-gpu --hide-scrollbars --window-size=1333,750 --virtual-time-budget=3000 --screenshot=out.png "file:///…/index.html?all#4"`.
   Check every slide fully built and the key intermediate steps (intro, each highlight,
   the "CHOSEN" moment). Look at the images, not the code.
3. Known pitfalls: find-and-replace that changes more than intended (e.g. breaking `px"`),
   badges overlapping headings, labels too low in contrast when dimmed, highlight frames
   on a dimmed picture (mark the picture `.keep`), screenshots taken mid-animation (use the
   check modes, which switch animations off). The spotlight dims **everything** revealed
   earlier, including arrows, connectors and list headings: mark the parts that frame the
   slide `.keep`. Titles that wrap to two lines push into the key line: shorten the title
   or move the content down.
   Note: `?all` hides `data-only` highlight frames; check them with `?step=k`.
   Use a throw-away browser profile for screenshots (`--user-data-dir=<temp dir>`) and loop
   over all slides in one small script.
4. **Word limit in HTML:** the 25-word rule counts all visible text except title, section
   label and page number. Diagram labels, legends and mock-up text count too; if a slide
   needs more, say why in the QA report.
5. Ask the user to click through once in a real browser; screenshots cannot show motion.

## Tools and fallbacks
| Need | First choice | Fallbacks |
|---|---|---|
| Render .pptx for QA / export PDF | LibreOffice (`scripts/render_slides.sh`) | Desktop app with a scriptable export (e.g. DeckCraft: start with `--control <port>`, send JSON lines `{"method":"command","params":{"command":"file.open","params":{"path":…}}}` then `file.export` with an output `.pdf` path) · ask the user to export from PowerPoint/Keynote/Google Slides |
| PDF pages → PNG | `pdftoppm` | `pypdfium2` (pip, no system install) |
| HTML screenshots | Headless Chrome/Chromium | Ask the user for screenshots of the steps |
| PDF of the HTML deck | Browser "Print to PDF" of `?all` per slide | The .pptx/PDF build |

Never bypass a failed download checksum when installing tools; pick a fallback instead.
