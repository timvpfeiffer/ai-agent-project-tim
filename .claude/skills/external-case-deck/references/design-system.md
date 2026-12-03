# Design system: Northwind dark editorial

The reference slides show the **visual style** only. Their titles are older question-style
headings; titles must still follow `storytelling.md` (full-sentence takeaways).

This is the house style, taken from the team's reference deck
(`assets/reference-deck.pptx`; rendered previews in `assets/reference-slides/`).
Look at the previews before building, and match them. Only deviate if the user asks.

## Canvas
- 16:9 widescreen, 13.33 × 7.5 in (pptxgenjs: `LAYOUT_WIDE`).
- Left/right margin 0.8 in. Content area 0.8 → 12.53 in.
- Background: solid near-black on every slide. No gradients, no photos, no decoration.

## Colors (also the PowerPoint theme "Northwind Dark Editorial")
| Role | Theme slot | Hex | Use |
|---|---|---|---|
| Background | dk1 | 0D0E11 | slide background |
| Text | lt1 | F3F3EF | titles, main text |
| Surface | dk2 | 17191E | cards, chat window, panels |
| Muted | lt2 | 9A9EA8 | subtitles, captions, secondary text |
| Accent (lime) | accent1 | C8F560 | section labels, focal element, positive result, icons |
| Alert (coral) | accent2 | FF5C5C | the failure / leak / risk only |
| Surface 2 | accent3 | 1F2229 | nested surfaces (e.g. chat bubble inside a card) |
| Border | accent4 | 2C3038 | 1 pt card borders, divider lines, connectors |
| Dim | accent5 | 6B707B | small labels ("OUR TEAM"), page numbers if needed |
| On-accent | accent6 | 11140A | text placed on a lime fill |
| Alert fill | — | 3A1E21 | background of an alert box (with coral border and text) |

Color rules:
- Lime marks *the one thing to look at*: one focal element or phrase per slide,
  plus section labels and icons. Never fill large areas with lime.
- Coral appears only where something goes wrong (the leak, the risky reply, the
  "1 leak → pause" rule). It is the visual signal for the problem in the story.
  Exceptions, used consistently across the deck: highlight frames that point the eye to a
  spot (HTML decks), and safeguard markers when the story pairs each risk with the
  safeguard that answers it (same icon, same coral). Otherwise make safeguards lime.
- Pair color with a label or icon; never rely on color alone.

## PowerPoint theme object (pptxgenjs + apply_theme.js from the pptx skill)
```js
const THEME = {
  name: "Northwind Dark Editorial",
  headFontFace: "Arial", bodyFontFace: "Arial",
  colors: { dk1: "0D0E11", lt1: "F3F3EF", dk2: "17191E", lt2: "9A9EA8",
            accent1: "C8F560", accent2: "FF5C5C", accent3: "1F2229",
            accent4: "2C3038", accent5: "6B707B", accent6: "11140A",
            hlink: "C8F560", folHlink: "9A9EA8" }
};
```

## Typography (Arial only)
| Element | Size | Style | Color |
|---|---|---|---|
| Deck title (title slide) | 48 pt | bold; 2 lines, 2nd line in lime | text / accent |
| Section label ("01 · SET THE SCENE") | 12 pt | bold, all caps, letter spacing 2 pt | accent (number + label) |
| Slide title | 28 pt | bold, max 2 lines | text |
| Key line under title | 18–20 pt | bold; 1–2 words in lime | text / accent |
| Main text / list items | 20–22 pt | regular, key words bold | text |
| Card title | 20 pt | bold | text |
| Card text, captions | 13–14 pt | regular | muted |
| Small labels ("OUR COMPANY", "NOW") | 11–12 pt | all caps, letter spacing 1.5–2 pt | dim or accent |
| Page number | 12 pt | bold, "n / N" | muted, bottom-right (right edge x ≈ 12.53 in, y ≈ 6.85 in), on every slide incl. the title slide |

## Slide frame (every content slide)
1. Section label at y ≈ 0.5 in: `0N   ·   SECTION NAME`
2. Slide title at y ≈ 0.95 in, width ≤ 10.8 in
3. Optional key line or step row (`1 Facts first   2 Follow the question …`, numbers in lime)
4. Main visual area from y ≈ 2.4 in
5. Optional muted one-line conclusion under the visual
6. Page number bottom-right

The section label is how the audience keeps track of where they are in the story.
Use the same 3–4 section names as on the title-slide agenda.

## Components (reuse; do not invent new styles)
- **Card**: rounded rectangle (corner radius ≈ 0.12 in), fill surface 17191E,
  1 pt border 2C3038. Inside: optional lime tag (small rounded square, lime fill,
  on-accent text, e.g. "A"), card title 20 pt bold, card text 14 pt muted.
- **Highlight card**: same, but 1 pt lime border (e.g. the "0 LEAK TESTING" box).
- **Alert card**: fill 3A1E21, 1 pt coral border, coral text (e.g. "Leak").
- **Info column** (title slide): thin 2C3038 top rule, small caps label in dim,
  bold 20 pt title, 14 pt muted text. Three columns side by side.
- **Chat mock-up**: card with a header row (lime dot + muted "Assistant name · date"),
  divider line, user bubble right-aligned in lime with on-accent bold text,
  assistant bubble left in surface 2; problematic phrase in coral bold,
  source chip as a coral-outlined pill.
- **Path / flow**: boxes = cards; connectors = 1 pt border-color lines with arrow;
  checkpoints = lime circles (≈ 0.4 in) with on-accent bold letter on the connector;
  the failure end-point = alert card with a coral connector leading to it.
- **Timeline**: thin horizontal line; circles at each step (current step filled lime,
  others lime outline); small caps lime label above 16 pt text per step.
- **Icon list**: 0.36 in lime line icon + 22 pt text, ≈ 0.68 in row spacing.
- **Result row**: lime check icons for passed criteria, coral icon for the stop rule.

## Icons
Thin line icons (e.g. Lucide style via react-icons), stroke in lime, ≈ 0.36 in,
rendered to PNG at ≥ 256 px as the pptx skill describes. One icon family only.
No emoji, clip art, stock photos or AI-generated images.

## Layouts
1. **Title**: section/eyebrow line (lime + muted), 2-line title, muted subtitle,
   3 info columns (company / team / case), agenda row (`01 … 02 … 03 …`), fictional-data note, no page number needed beyond "1 / N".
2. **Visual + text**: icon list or short text left (≈ 5.5 in), visual card right (≈ 5.3 in).
3. **Full-width visual**: path, matrix or timeline across the content width, cards below.
4. **Statement**: section label, one large sentence, optional single visual.
5. **Closing**: key line + highlight card with the success criteria.

## Visual types (pick what carries the idea)
| Visual | Use when |
|---|---|
| Chat mock-up | showing how an AI assistant behaves (normal vs. failure) |
| Path with checkpoints | a request flow where things can fail at points; reuse across slides, highlight the active checkpoint |
| Hypothesis cards (A/B/C) | presenting competing explanations side by side |
| Hypothesis × evidence matrix | showing which log signal separates which explanation |
| Timeline | next steps (Now / within N days / Then / Future) |
| Highlight card with result row | success metric / proof ("21 test questions → 0 leaks") |
| Metric callout | one number matters: large lime number, muted meaning below |

Every visual needs a heading (the section label + title, or a small caps label
inside the card like "0 LEAK TESTING") and a one-line "what to notice" caption or
conclusion line.
