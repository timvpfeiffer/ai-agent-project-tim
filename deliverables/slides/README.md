# Final Presentation: Interactive Slides

The final talk (10 minutes including a live demo) exists in two versions built from the
same content and the same speaker notes:

| File | What it is | Use it for |
| --- | --- | --- |
| [index.html](index.html) | Interactive browser deck with click-by-click animations | Presenting live |
| [Northstar_Assistant.pdf](Northstar_Assistant.pdf) | Static PDF, 9 slides | Submission, fallback, reading |
| [Northstar_Assistant.pptx](Northstar_Assistant.pptx) | PowerPoint with speaker notes | Editing, fallback |

## Present the interactive deck

Open `index.html` in Chrome (double-click, or drag it into a browser window). It works
offline; it only loads the local screenshot in [../../assets/demo/](../../assets/demo/).

| Key | Action |
| --- | --- |
| → / Space / click | Next step (each click reveals one new thought) |
| ← | Previous step |
| **N** | Speaker notes |
| **T** | 10-minute countdown (turns red in the last minute) |
| **F** | Fullscreen |
| Home | Back to slide 1 |

A thin lime line at the bottom shows how far into the talk you are. On slide 6, clicking a
demo question copies it, ready to paste into the app.

## The storyline and what each click shows

The animations follow the speaker notes sentence by sentence. Earlier items dim
("spotlight"), so the audience always looks at the newest point; red frames point to the
exact spot in a picture or diagram.

| # | Slide | Clicks |
| --- | --- | --- |
| 1 | From keyword search to LLM agent | The northstar labs logo lights up large in the centre and moves to its corner **only on the first click** → title → company → AI product manager → focus and agenda |
| 2 | Today's assistant finds snippets but cannot answer Leo | **"Meet StarBot"**: the agent's mascot appears large, then docks top right → Leo's question is typed in → the old answer without AI slides in → three problems, each with a red frame on the matching spot in the screenshot → closing sentence |
| 3 | An LLM could answer, but it brings four new risks | Four risk cards flip in, each with its own symbol (❝ invented facts · 🔒 leaked records · 💉 injected instructions · ✋ actions on its own) → closing sentence |
| 4 | One LLM agent, five narrow tools, all data checked in code | Leo → question → AI agent → tools and company systems → a light dot travels through the system and the answer comes back → the four safeguards pop up where they act, each highlighting what it protects (🔒 access, 💉 injection, ✋ approval, ❝ sources) → search modes |
| 5 | Hybrid search with bge-small won the comparison | Three options appear and their scores count up (76 → 90 → 97 %) → "CHOSEN" lands on the winner, the others dim |
| 6 | Live demo: three cases | Three cards with the exact demo questions, typed in one by one |
| 7 | Safety held in every run | 0 permission leaks → 0 actions without approval → 97 % evidence → four checks tick off |
| 8 | A proof of concept to demonstrate, not yet for real use | Decision → what the proof of concept is today → what is missing for a final product, item by item |
| 9 | Thank you · Questions and feedback? | Fades in |

The same symbol marks a risk on slide 3 and the safeguard that answers it on slide 4.

## Brand elements (original drawings)

- **northstar labs logo:** a four-pointed lime star with a small spark (drawn in the deck).
- **StarBot**, the agent's mascot: an original retro robot with a north-star antenna, a
  winking face and a check mark on its chest
  ([../../assets/brand/starbot.svg](../../assets/brand/starbot.svg), [.png](../../assets/brand/starbot.png)).

## How it was made

The deck was built with the `external-case-deck` skill and Claude Code, in approved steps:
storyline (titles only) → slide content → animation plan per slide ("what you say → what
appears on each click") → single-slide previews of complex slides (the architecture slide went
through several rounds) → build → visual check. Design: dark background, lime for the one
thing to look at, coral for risks and safeguards, Arial, plain language for a non-technical
audience.

| File | Role |
| --- | --- |
| [build_deck.js](build_deck.js) + [arch.js](arch.js) | Build the .pptx (pptxgenjs); `arch.js` draws the architecture slide; the speaker notes live here |
| [html_template.html](html_template.html) | The interactive engine (steps, spotlight, highlights, intros, counters, notes, timer) and the slide layouts |
| [gen_html.py](gen_html.py) | Fills the template (cards, icons, systems) and copies the speaker notes from `build_deck.js` into `index.html` |
| [icons.json](icons.json) | Line icons as inline SVG, so the deck works offline |

### Rebuild

```bash
# Interactive deck (needs only Python 3)
python3 deliverables/slides/gen_html.py

# PowerPoint (needs Node.js with pptxgenjs, react, react-dom, react-icons, sharp)
NODE_PATH=<node_modules> node deliverables/slides/build_deck.js . deliverables/slides/Northstar_Assistant.pptx
```

The PDF was exported from the .pptx (DeckCraft on macOS; PowerPoint, Keynote or LibreOffice work too).

### Check without clicking

The deck has two check modes, used for automated screenshots with headless Chrome:

- `index.html?all#4`: slide 4 fully built, without animation
- `index.html?step=5#4`: slide 4 at click 5 (spotlight and red frames visible)

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --window-size=1333,750 --screenshot=slide4.png "file://$PWD/deliverables/slides/index.html?all#4"
```

Screenshots cannot show motion, so the deck was also clicked through once in the browser.
