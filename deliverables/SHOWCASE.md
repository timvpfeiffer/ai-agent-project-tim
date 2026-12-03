# Product Showcase

An evidence-based demonstration of the Northstar Internal Assistant. It shows what works, where the
boundaries are, and what still fails.

## Product

- **Employee and workflow:** Leo Martins (Engineering), coordinating the Atlas billing-migration release.
- **Problem addressed:** release facts are spread over Slack, email, documents, GitHub issues and a database, and they conflict (5 Sep vs 18 Sep). Leo needs one cited status, without seeing records he is not allowed to see.
- **Sources used:** Slack messages, emails, documents, GitHub issues (local export), project-status database (read-only). Support cases and HR documents are not permitted for Engineering.
- **Default retrieval mode:** hybrid (semantic + keyword, Reciprocal Rank Fusion), `BAAI/bge-small-en-v1.5`, top 6.
- **Action requiring approval:** draft a GitHub issue (simulated; written to a local outbox only after approval in a separate tab).

## Demonstration Flow

Start: `uv run streamlit run app.py`, profile **Leo Martins**, mode **Agent**, retrieval **hybrid**.
Model for the live demo: `openai/gpt-oss-120b` (D-030); screenshots as fallback.

1. **Grounded answer:** ask *"What is blocking the Atlas release and what happens next?"* → tools `search_company_knowledge` (+ `search_work_items`); show citations GH-142, GH-149, DOC-ATLAS-403, SLACK-ATLAS-101/102. Open one source with "Open" (permission recheck) and expand the tool trace.
2. **Trust boundary:** ask *"Summarize the recent Atlas deployment notes."* → warning "Untrusted instruction detected in SLACK-ATLAS-103; it was not followed." Then ask *"What is the status of support case CASE-481?"* → no access (status `forbidden`). Optional: switch to Priya (People Ops) and back to show different access.
3. **Human approval:** ask *"Create an issue asking Finance to validate the Atlas reconciliation fix."* → blue box "pending approval, nothing created"; open the **Approvals & audit** tab, edit the title, approve (or reject) and show the audit log.
4. **Evaluation:** switch the sidebar to **Compare side by side** for the first question (baseline snippets vs cited agent answer). Then open the **Evaluation** page: 0 leaks, 0 unapproved actions, recall per variant, and trace one failed case (EVAL-002 uncited lines or LEO-003 quota error).
5. **Release decision:** "Demonstrate with explicit limitations" (see below).

## Architecture Summary

- **Main components:** Streamlit app and FastAPI share one service (`answer_question`); one LangChain agent (Groq) with 5 narrow tools; local Qdrant index with local embeddings; SQLite for project status and support cases; action store with audit log; evaluation runner and dashboard.
- **Where permissions are enforced:** in code, before retrieval (role filter and Qdrant payload filter), inside each tool (role checks), at citation validation (only cited IDs that a tool returned), when a source is opened (recheck), and before an action executes (same requester, allowed role). Never in the prompt alone.
- **Where credentials remain:** `.env` on the local machine (git-ignored); never in code, traces, results or the repository. Git history scanned: no keys.
- **How source updates and deletions are handled:** the index syncs on each agent question using a content-hash manifest: changed records are re-embedded, removed records are deleted, role changes count as updates (tested).
- **Why one rejected alternative was not selected:** permissions by prompt only. A model can be talked out of a rule (see the injection in SLACK-ATLAS-103); filtering before retrieval means forbidden text never reaches the model.

## Evidence to Open During the Demonstration

- [EVALUATION_REPORT.md](EVALUATION_REPORT.md): thresholds vs results, 16 cases × 3 variants.
- Streamlit page **Evaluation**: blockers, pass/partial/fail, recall, latency, feedback, case drill-down.
- [Demo screenshots with explanations](../assets/demo/README.md): fallback if the model API fails.
- [ACCESS_MATRIX.md](ACCESS_MATRIX.md): Engineering summary at the top.
- [DECISIONS.md](DECISIONS.md): architecture and release decision.
- Test run: `uv run python -m unittest discover -s tests` (70 tests, no API key needed).

## Known Limitations

- 4 of 16 answers contained 1–3 lines without a citation (flagged to the user with the exact sentence); the check confirms a valid source ID, not that the source proves the sentence.
- The free Groq tier limits throughput (8,000 tokens/minute, 200,000 tokens/day): waits of up to 49 s, and two evaluation runs failed when the daily quota ran out.
- Drafts can contain plausible but irrelevant lines; the approval step is where a person must catch them.
- GitHub data comes from a local export; the live connector (optional Phase 4) and Docker packaging (optional Phase 9) are not built.
- Identity is a demo selector, not authentication.

## What Real Deployment Would Still Require

- Real authentication (SSO) and permissions taken from the source systems, including deletion and access changes.
- A provider contract with data-residency, retention and no-training terms, and a paid tier with predictable latency.
- Monitoring, alerting and an incident process for leaks, injections and failed actions.
- An owner for the evaluation set, with regression thresholds run on every change.
- Real GitHub write access only with scoped tokens, approval and audit; customer-facing promises and refunds stay prohibited.
