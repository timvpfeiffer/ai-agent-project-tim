#!/usr/bin/env python3
"""Automated checks for a .pptx deck: word count, speaker notes, slide numbers.

Usage: python3 check_deck.py deck.pptx [--max-words 25] [--min-notes 40]
The slide title (title placeholder, or the largest text) is excluded from the
word count. Diagram labels are counted, so treat word-count flags as a prompt
to look, not an automatic failure. Exits with code 1 if any issue is found.
"""
import re
import sys
import argparse
from pptx import Presentation


def shape_texts(shape):
    if shape.shape_type == 6:  # group
        for s in shape.shapes:
            yield from shape_texts(s)
    elif shape.has_text_frame:
        t = shape.text_frame.text.strip()
        if t:
            yield shape, t


def find_title(slide, items):
    t = slide.shapes.title
    if t is not None and t.has_text_frame and t.text_frame.text.strip():
        return t
    best, best_size = None, -1
    for shape, _ in items:
        for p in shape.text_frame.paragraphs:
            for r in p.runs:
                size = r.font.size.pt if r.font.size else 0
                if size > best_size:
                    best, best_size = shape, size
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("--max-words", type=int, default=25)
    ap.add_argument("--min-notes", type=int, default=40)
    a = ap.parse_args()

    prs = Presentation(a.deck)
    n = len(prs.slides)
    issues = 0
    for i, slide in enumerate(prs.slides, 1):
        items = [it for sh in slide.shapes for it in shape_texts(sh)]
        title = find_title(slide, items)
        title_text = title.text_frame.text.strip() if title else ""
        body = [t for s, t in items if s is not title]
        num_pat = re.compile(rf"^\s*{i}\s*(/\s*{n})?\s*$")
        has_num = any(num_pat.match(t) for t in body)
        body = [t for t in body if not num_pat.match(t)]
        words = sum(len(re.findall(r"\w+", t)) for t in body)
        notes = ""
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text.strip()
        nwords = len(re.findall(r"\w+", notes))

        probs = []
        if words > a.max_words:
            probs.append(f"{words} words of visible text (max {a.max_words}; includes diagram labels, check visually)")
        if nwords < a.min_notes:
            probs.append(f"speaker notes too short or missing ({nwords} words)")
        if i > 1 and not has_num:
            probs.append(f'no page number "{i} / {n}" found')
        if i > 1 and title_text and len(title_text.split()) <= 3:
            probs.append(f'title "{title_text}" looks like a topic label, not a takeaway')

        print(f"[{'OK ' if not probs else 'FIX'}] Slide {i}: {title_text[:70]!r}")
        for p in probs:
            print(f"        - {p}")
        issues += len(probs)

    print(f"\n{n} slides, {issues} issue(s).")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
