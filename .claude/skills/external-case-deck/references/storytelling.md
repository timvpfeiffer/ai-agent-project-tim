# Storytelling for external decks

## Why this matters
An external audience sees each slide once, for about a minute. They follow the
reasoning only if every slide answers the question the previous slide raised.
The titles are the spine of that chain.

## Storyline patterns

### Case pattern (default for incidents, triage, root-cause work)
1. **Who we are and what this is about**: company, team, the case in one line
2. **How it should work**: normal behaviour, ideally shown as a mock-up
3. **What went wrong**: the failure, shown the same way for contrast
4. **What could explain it**: the 2–3 most plausible explanations
5. **How we tell them apart**: the evidence or checks that separate the explanations
6. **What we found / what we conclude**: (if the case has a result)
7. **What we do next**: the recommendation
8. **How we know it worked**: the success metric or test
9. **Takeaway / ask**: one sentence the audience should remember

### Decision pattern (option comparison, build-vs-buy, prioritisation)
Situation → Problem → Options → Criteria → Comparison → Recommendation → Risks → Next steps

### SCQA (short pitch, 3–5 slides)
Situation → Complication → Question → Answer

## Title rules
- Full sentence with a verb, max ~12 words.
- States the takeaway, not the topic.
- Uses the audience's words, not internal jargon.
- Connects to the previous slide (the chain should read as one argument).

| Topic label (avoid) | Takeaway title (use) |
|---|---|
| Hypotheses | Three explanations fit what we saw |
| Log analysis | The logs tell the three explanations apart |
| Recommendation | We fix permissions first, then the prompt |
| Validation | "0 Leak Testing" proves the fix holds |
| Team | Three AI PMs, one HR assistant that overshared |

## Making the train of thought visible
- Show the path, not just the destination: what you considered and why you ruled
  things out is often more convincing than the conclusion itself.
- Reuse one visual across slides when the story moves along it (e.g. the same
  checkpoint path, with the active checkpoint highlighted each time). Recurring
  visuals help an outsider keep their bearings.
- Use contrast: normal vs. failure, before vs. after, hypothesis vs. evidence.
- End with a single sentence the audience can repeat to a colleague.

## Speaker notes
- 60–100 words per slide, spoken style, short sentences.
- Contain details, numbers, caveats and transitions ("So the question is…").
- Start each note with the slide's takeaway in one sentence.

## Plain language for non-technical audiences
Assume nobody in the room knows the tools, models or code. Technical words are allowed
only when the talk truly needs them, and then with a few explaining words the first time.
Names of tools, files, models and libraries go into the speaker notes.

| Avoid (technical) | Say instead (plain) |
|---|---|
| Hybrid retrieval with RRF | Search by keywords and by meaning, combined |
| Semantic search / embeddings | Search by meaning |
| Recall 0.97 | Found 97 % of the right sources |
| Role-based access control, payload filter | Each person only sees what their role allows |
| Prompt injection | A hidden instruction in a document that tries to trick the AI |
| Human-in-the-loop approval | Nothing happens until a person clicks "approve" |
| p95 latency | Answers usually arrive within a few seconds |
| Regression runs | Re-testing after every change |
| LLM agent with tool calling | An AI assistant that looks things up in your systems |

Self-check for every title and on-slide line: *Would a colleague from sales or finance
understand this without asking?* If not, rewrite it.
