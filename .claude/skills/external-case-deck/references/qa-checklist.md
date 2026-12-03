# Visual QA checklist

Check every rendered slide (PNG), not the code. Many problems are only visible rendered.

## Per slide
- [ ] Title is a full-sentence takeaway (≤ ~12 words), not a topic label
- [ ] One idea only
- [ ] Visible text ≤ 25 words beyond title and diagram labels
- [ ] Has a visual (except title / statement / closing), and the visual carries the idea
- [ ] Visual has a heading AND a "what to notice" caption
- [ ] All diagram elements are labelled; no unexplained letters, colors or icons
- [ ] Section label ("0N · SECTION") present and matches the agenda
- [ ] Lime used for one focal element (plus labels/icons); coral only for the failure or risk
- [ ] No text overflow, clipping, overlap or tiny text (< 14 pt)
- [ ] Sufficient contrast on the dark background
- [ ] Page number "n / N" bottom-right on every slide, including the title slide
- [ ] Speaker notes present, 60–100 words, start with the takeaway
- [ ] No internal jargon, file names or confidential details
- [ ] No unexplained technical term: a non-technical listener understands every title and line (see "Plain language" in `storytelling.md`)
- [ ] Logos, mascots and characters are original drawings, not copies of existing ones

## Whole deck
- [ ] Titles read in order tell the complete argument
- [ ] Recurring visuals are identical in style and position across slides
- [ ] Matches the reference slides in `assets/reference-slides/` (colors, Arial sizes, card style, margins, page number position)
- [ ] Consistent fonts, colors, spacing and icon style
- [ ] Slide count fits the talk length (~1 per minute)
- [ ] Ends with one sentence the audience can remember

## Interactive HTML deck (if built)
- [ ] Each click shows exactly one new thought; no click shows nothing
- [ ] The eye is led to the right spot: spotlight dims earlier items, highlight frames point into pictures and diagrams
- [ ] Titles, the chosen option and pictures that highlights point into stay bright (`.keep`)
- [ ] Intro logo or mascot moves to its corner only on click
- [ ] Animation order matches the speaker notes sentence by sentence
- [ ] Check-mode screenshots reviewed: every slide with `?all`, key intermediate steps with `?step=k`
- [ ] Speaker notes, timer and fullscreen work; the deck works offline
- [ ] Same content and notes as the .pptx/PDF
- [ ] User clicked through once and confirmed the motion

Report to the user: which items failed, what was fixed, and anything left open.
