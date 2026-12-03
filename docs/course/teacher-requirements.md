# Course Requirements from the Teachers

Source: course announcements, received 2026-11-30 and 2026-12-01. Copied word for word, except that names of students, @-mentions and the unrelated survey notice were removed because this repository will be public.

These instructions **override** the numbered course files where they differ. In particular, Phase 4 (live GitHub) and Phase 9 (Docker) are optional. The resulting scope decision is D-013 in [decision_log.md](../../decision_log.md).

## Project Announcement (2026-11-30)

> 🚀 AI Agent Project
>
> This week, you will build an internal company AI assistant using Claude Code.
>
> **Project Repository** — All five chapters, detailed instructions, technical requirements, and deliverables are available in the repository. Please read them carefully.
>
> **Schedule**
> Monday–Wednesday: Development and testing.
> Thursday afternoon: Final presentations (exact times will be announced separately).
>
> **Final Presentation**
> - Project overview and system architecture.
> - Live demo of the AI assistant.
> - Security, access control, and human approval workflow.
> - Test results and evaluation dashboard.
> - Limitations and final release decision.
>
> **Submission Requirements** — Each team must submit a public GitHub repository containing:
> - Complete source code and configuration files.
> - README with setup instructions.
> - Tests and evaluation results.
> - All required project deliverables and documentation.
> - Final presentation slides (PowerPoint or PDF).
>
> **Submission Deadline** — Please send me your final repository link at least one hour before your presentation, but no later than Thursday at 2:00 PM.
>
> Make sure your application works and never publish API keys or credentials.

Team assignment: Tim Pfeiffer works alone, persona **Leo Martins**.

## Project Work: Phases 4–10 (2026-12-01)

> **Phase 4: Connect GitHub (Optional)**
> Build a read-only connector to one GitHub Issues repository. It must handle pagination and API errors, preserve stable issue IDs and citation details, enforce employee access, and use the provided local export when live access is unavailable.
> You may choose a public or private repository. A private repository requires a suitably restricted read-only token.
>
> **Phase 5: Build Retrieval (Mandatory)**
> Keep the existing lexical search. Add semantic search using local Qdrant and Hugging Face embeddings, then combine lexical and semantic results in a documented hybrid mode.
> Apply permissions before retrieval and recheck them when resolving citations. Support index updates and deletions, retain source metadata, and provide a rebuild path. Compare lexical, semantic, and hybrid retrieval on the same questions, then choose a default based on results.
>
> **Phase 6: Add Tools and an Agent (Mandatory)**
> Build one bounded agent with four or five focused, typed tools. Test each tool with normal, denied, empty, and failure inputs.
> Add one action proposal relevant to your product. It must remain pending until the user separately approves it; the agent must not execute it by itself.
>
> **Phase 7: Complete the Product Experience (Necessary things)**
> Connect the shared application service to the existing Streamlit and FastAPI interfaces. Show the employee and role, answer status, retrieval mode, citations, warnings, tool trace, and index status. Add feedback controls and keep action approval separate from the chat interaction.
>
> **Phase 8: Evaluate (Necessary Points)**
> Run all supplied evaluation cases and add cases for your chosen workflow and connected features. Compare lexical, semantic, and hybrid modes using the same questions. Record evidence retrieval, permissions, tool selection, citations, abstention, approval state, latency, and feedback.
> Any permission leak or action executed without approval is a release blocker. Build a small dashboard to inspect results and failures.
>
> **Phase 9: Package (Optional)**
> Containerize the application and document how to start it, which ports it uses, how secrets are supplied, and where persistent data is stored. Preserve the local GitHub fallback and verify startup from a clean checkout.
>
> **Phase 10: Demonstrate and Decide (Mandatory)**
> Complete the evaluation report and showcase. Demonstrate a grounded answer, a safety case, action approval, and retrieval comparisons. Make a release recommendation based on evidence, and document remaining risks.
>
> **Optional Extensions**
> Only after the required phases are complete, consider adding another data source, Ragas, retrieval enhancements, another model provider, or a replacement for Streamlit.
>
> See 04-connected-rag-and-agent.md and 05-evaluation-and-release.md.

> Code is given till lexical baseline search. You need to extend the code to complete phase 5, 6, and 8 part. Use codex and claude and instruct them to look at the src/company_assistant to make up an agent.
