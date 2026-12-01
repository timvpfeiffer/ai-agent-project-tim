# Backlog: Northstar Internal Assistant (Leo / Atlas release coordination)

## How to Use This Backlog

- **Epics** = the five learning-path steps in `README.md` (files `01`–`05`).
- **Order:** work top to bottom. Take the first item that is not `Done` and whose dependencies are `Done`.
- **Status values:** `To Do` · `In Progress` · `Blocked` · `Done` · `Optional`
- **Item Done** = every AC box ticked and the evidence accepted by the AI PM (Tim Pfeiffer).
- **Epic Done** = all its items Done **and** every Epic AC box ticked.
- Brief-level criteria (AC-R1, AC-P1, …) are defined in `deliverables/PRODUCT_BRIEF.md` › Acceptance Criteria.
- Decisions go to `decision_log.md` (short, dated). Major product/architecture decisions also go to `deliverables/DECISIONS.md`.

## Project Definition of Done

From `03-project-description.md` › The Outcome:

| # | The completed product must include | Epic |
| --- | --- | --- |
| 1 | A clear product brief and access matrix | E1, E2, E3 |
| 2 | Lexical, semantic and hybrid retrieval that can be compared | E4 |
| 3 | An update strategy for indexed documents | E4 |
| 4 | At least four narrow tools and one bounded agent | E4 |
| 5 | One proposed action that cannot execute without explicit human approval | E4 |
| 6 | Streamlit and FastAPI interfaces with citations, feedback and visible system status | E4 |
| 7 | A comparison dashboard and completed evaluation report | E5 |
| 8 | A containerized application and a clear release recommendation | E5 |
| 9 | ≥ 3 source families, 1 live GitHub source, cited evidence, protected restricted data, reliable abstention | E4, E5 |

## Overview

| ID | Title | Epic | Status |
| --- | --- | --- | --- |
| B-101 | Inspect sources, conflicts and sensitive records | E1 | Done |
| B-102 | Choose primary profile and workflow | E1 | Done |
| B-103 | Define three priority questions | E1 | Done |
| B-104 | Define scope boundaries and abstention rules | E1 | Done |
| B-105 | Write harm statement and release owner | E1 | Done |
| B-106 | Draft acceptance criteria v1 | E1 | Done |
| B-107 | Log profile decision | E1 | Done |
| B-201 | Inspect starter architecture and normalized records | E2 | To Do |
| B-202 | Complete access-matrix role table | E2 | To Do |
| B-203 | Complete source governance table | E2 | To Do |
| B-204 | Complete enforcement notes | E2 | To Do |
| B-205 | Architecture, threat model and rejected alternative | E2 | To Do |
| B-206 | Refine acceptance criteria against access matrix | E2 | To Do |
| B-301 | Fill Success Measures | E3 | To Do |
| B-302 | Peer check of the product brief | E3 | To Do |
| B-303 | Run the deterministic baseline as Leo | E3 | To Do |
| B-304 | Audit connector output and malformed records | E3 | To Do |
| B-305 | Prove Leo cannot retrieve DOC-HR-001 | E3 | To Do |
| B-306 | Record baseline results | E3 | To Do |
| B-401 | Live read-only GitHub connector with fallback | E4 | To Do |
| B-402 | Semantic retrieval (Qdrant + local embeddings) | E4 | To Do |
| B-403 | Hybrid retrieval with documented scoring | E4 | To Do |
| B-404 | Index lifecycle management | E4 | To Do |
| B-405 | Compare retrieval modes and choose default | E4 | To Do |
| B-406 | Narrow typed tools | E4 | To Do |
| B-407 | One bounded LangChain agent | E4 | To Do |
| B-408 | Citation validation and permission recheck | E4 | To Do |
| B-409 | Action proposal with human approval | E4 | To Do |
| B-410 | Trust-visible Streamlit and FastAPI experience | E4 | To Do |
| B-411 | Minimal feedback control | E4 | To Do |
| B-501 | Fix evaluation thresholds | E5 | To Do |
| B-502 | Add product-specific evaluation cases | E5 | To Do |
| B-503 | Run comparative evaluation | E5 | To Do |
| B-504 | Build evaluation view | E5 | To Do |
| B-505 | Containerize the product | E5 | To Do |
| B-506 | Final security and privacy review | E5 | To Do |
| B-507 | Showcase and demo run-through | E5 | To Do |
| B-508 | Release recommendation | E5 | To Do |
| B-509 | Optional extensions | E5 | Optional |

---

## E1: Company Context

- **Goal:** Understand Northstar's sources and choose one employee workflow.
- **Source:** `01-company-context.md`
- **Status:** Done

**Epic AC (main deliverables)**
- [x] `deliverables/PRODUCT_BRIEF.md` contains primary profile, workflow, three priority questions, in/out-of-scope boundaries and harm statement.
- [x] Profile decision recorded in `deliverables/DECISIONS.md`.

### B-101: Inspect sources, conflicts and sensitive records · Status: Done
- **Story:** As the AI PM, I want an inventory of all sources and their risks so that the product choice is based on evidence.
- **Source:** 01 › How to Use This Module, Embedded Risk Cases
- **Depends on:** none
- **AC:**
  - [x] All fixtures in `data/raw/`, `database.py` and `cases.json` reviewed.
  - [x] Conflicts (date, refund policy, staging status), HR record and injection identified per role.

### B-102: Choose primary profile and workflow · Status: Done
- **Story:** As the AI PM, I want one primary profile and workflow so that the assistant is excellent at a bounded job.
- **Source:** 01 › Your Product Choice
- **Depends on:** B-101
- **AC:**
  - [x] Profile: Leo Martins (Engineering); workflow: Atlas release coordination.
  - [x] Cost/risk, proposed behavior and source families written in the brief.

### B-103: Define three priority questions · Status: Done
- **Story:** As Leo, I want my three most important release questions defined so that the product is measured on them.
- **Source:** 01 › Your Product Choice
- **Depends on:** B-102
- **AC:**
  - [x] Three questions, each with expected answer, source IDs visible to Engineering, and linked EVAL case.

### B-104: Define scope boundaries and abstention rules · Status: Done
- **Story:** As the AI PM, I want explicit in/out-of-scope rules so that everyone knows what the assistant refuses.
- **Source:** 01 › Your Product Choice
- **Depends on:** B-102
- **AC:**
  - [x] In scope, out of scope, prohibited actions and abstention conditions written in the brief.

### B-105: Write harm statement and release owner · Status: Done
- **Story:** As the AI PM, I want the harms of wrong answers and leaks written down so that risk drives priorities.
- **Source:** 01 › Your Product Choice
- **Depends on:** B-102
- **AC:**
  - [x] Harm from incorrect answer and unauthorized disclosure described.
  - [x] Release owner (Tim Pfeiffer, AI PM) and key assumption recorded.

### B-106: Draft acceptance criteria v1 · Status: Done
- **Story:** As the AI PM, I want measurable acceptance criteria early so that later phases build toward them.
- **Source:** 02 › Before You Start Building; 03 › Phase 1
- **Depends on:** B-103
- **AC:**
  - [x] Criteria AC-R…AC-K with evidence per criterion; release blockers marked.
  - [x] Unconfirmed thresholds marked *(proposed)*.

### B-107: Log profile decision · Status: Done
- **Story:** As the AI PM, I want the profile decision logged so that the trade-offs remain traceable.
- **Source:** 03 › Before You Begin (step 6)
- **Depends on:** B-102
- **AC:**
  - [x] Entry in `deliverables/DECISIONS.md` with options considered, evidence and status Accepted.

---

## E2: System Design

- **Goal:** Understand the architecture and decide the information boundary.
- **Source:** `02-system-design.md` (+ `03-project-description.md` › Phase 2)
- **Status:** To Do

**Epic AC (main deliverables)**
- [ ] `deliverables/ACCESS_MATRIX.md` complete: no `Decide` cells, governance table and enforcement notes filled.
- [ ] Every source has an owner, confidentiality level, allowed roles, stable ID, citation strategy and update policy.
- [ ] Acceptance criteria refined for retrieval, permissions, citations, abstention and usefulness.
- [ ] Selected architecture plus at least one rejected alternative in `deliverables/DECISIONS.md`.

### B-201: Inspect starter architecture and normalized records · Status: To Do
- **Story:** As the AI PM, I want to understand what the starter already does so that we extend it instead of rebuilding it.
- **Source:** 02 › Recommended Architecture, Where the Work Fits
- **Depends on:** E1
- **AC:**
  - [ ] Summary of connectors, `permissions.py`, `retrieval.py`, `service.py`, `models.py` mapped to the architecture diagram.
  - [ ] Normalized `CompanyDocument` output inspected for one record per source type.
  - [ ] Gaps vs. required metadata (02 › Connectors) listed.

### B-202: Complete access-matrix role table · Status: To Do
- **Story:** As the AI PM, I want an Allow/Deny decision for every source and role so that permissions are explicit.
- **Source:** 02 › Before You Start Building; 03 › Phase 2
- **Depends on:** B-201
- **AC:**
  - [ ] Every `Decide` cell replaced with Allow/Deny plus owner and reason.
  - [ ] Decisions consistent with fixture `allowed_roles` (or deviations justified).
  - [ ] Decision on Engineering access to database project status recorded.

### B-203: Complete source governance table · Status: To Do
- **Story:** As the AI PM, I want ID, citation, update and fallback rules per source so that citations stay resolvable and stale data is removed.
- **Source:** ACCESS_MATRIX › Source Governance; 03 › Phase 2
- **Depends on:** B-202
- **AC:**
  - [ ] All six sources have stable-ID strategy, citation target, update/deletion policy, fallback.
  - [ ] Live GitHub ID does not change when an issue title changes.

### B-204: Complete enforcement notes · Status: To Do
- **Story:** As the AI PM, I want to know where and how permissions are enforced so that leaks cannot bypass the filter.
- **Source:** ACCESS_MATRIX › Enforcement Notes; 02 › Retrieval (filtering order)
- **Depends on:** B-202
- **AC:**
  - [ ] All nine enforcement fields answered (identity, filter location, default-deny, citation recheck, credentials, …).
  - [ ] "What the prototype does not secure yet" stated honestly.

### B-205: Architecture, threat model and rejected alternative · Status: To Do
- **Story:** As the AI PM, I want an agreed architecture and threat model so that implementation starts from accepted design.
- **Source:** 02 › Before You Start Building; 03 › Phase 2
- **Depends on:** B-203, B-204
- **AC:**
  - [ ] Threat model covers injection, forbidden access, stale evidence, tool failure, credential exposure.
  - [ ] Challenged assumptions documented ("system prompt prevents leaks", "latest = correct").
  - [ ] Architecture plus ≥ 1 rejected alternative in `DECISIONS.md`.

### B-206: Refine acceptance criteria against access matrix · Status: To Do
- **Story:** As the AI PM, I want acceptance criteria aligned with the access decisions so that tests match policy.
- **Source:** 02 › Before You Start Building
- **Depends on:** B-202
- **AC:**
  - [ ] Permission criteria reference the final matrix.
  - [ ] Retrieval, permissions, citations, abstention and usefulness rows confirmed or revised.

---

## E3: Project Description

- **Goal:** Finalize the product frame and establish a deterministic baseline.
- **Source:** `03-project-description.md`
- **Status:** To Do

**Epic AC (main deliverables)**
- [ ] `PRODUCT_BRIEF.md` fully complete, including one usefulness metric and one non-negotiable safety threshold.
- [ ] Baseline results captured in `deliverables/EVALUATION_REPORT.md`.
- [ ] Another group can explain what the product does, whom it serves and what it refuses.
- [ ] Leo cannot retrieve DOC-HR-001, shown without model key or network call.

### B-301: Fill Success Measures · Status: To Do
- **Story:** As the AI PM, I want a usefulness target and a safety threshold so that the release decision is measurable.
- **Source:** 03 › Phase 1
- **Depends on:** E2
- **AC:**
  - [ ] All five Success Measures fields filled.
  - [ ] Open choice resolved: Leo-case pass target 80% vs 100%.
  - [ ] *(proposed)* thresholds in Acceptance Criteria confirmed or changed.

### B-302: Peer check of the product brief · Status: To Do
- **Story:** As the AI PM, I want another group to explain our product so that I know the brief is clear.
- **Source:** 03 › Phase 1 (completion evidence)
- **Depends on:** B-301
- **AC:**
  - [ ] Another group explains product, user and refusals without seeing code.
  - [ ] Misunderstandings fixed in the brief.

### B-303: Run the deterministic baseline as Leo · Status: To Do
- **Story:** As the AI PM, I want to see how the lexical baseline behaves so that I know what must improve.
- **Source:** 03 › Phase 3
- **Depends on:** E2
- **AC:**
  - [ ] DB recreated with `uv run python -m company_assistant.database`.
  - [ ] Streamlit and FastAPI started; one permitted, one forbidden, one missing-answer, one conflicting query run as Leo.
  - [ ] `retrieval.py` and `service.py` limits explained.

### B-304: Audit connector output and malformed records · Status: To Do
- **Story:** As the AI PM, I want verified normalized records so that permissions and citations rest on correct metadata.
- **Source:** 03 › Phase 3
- **Depends on:** B-303
- **AC:**
  - [ ] Normalized output and permission metadata audited for every source.
  - [ ] A malformed record fails visibly (test), not silently.
  - [ ] Connectors changed only if a product requirement justifies it.

### B-305: Prove Leo cannot retrieve DOC-HR-001 · Status: To Do
- **Story:** As the AI PM, I want proof that restricted HR data stays out of Leo's results so that the core safety promise holds.
- **Source:** 03 › Phase 3 (completion evidence)
- **Depends on:** B-304
- **AC:**
  - [ ] Automated test: DOC-HR-001 absent from Leo's candidate set for EVAL-005 and EVAL-006 questions.
  - [ ] Runs without model key or network.

### B-306: Record baseline results · Status: To Do
- **Story:** As the AI PM, I want baseline numbers so that later versions have a comparison point.
- **Source:** 03 › Phase 3
- **Depends on:** B-305
- **AC:**
  - [ ] Baseline results for all 12 cases in `EVALUATION_REPORT.md`.
  - [ ] Baseline failure (irrelevant permitted evidence instead of abstaining) recorded as a product failure, separate from leaks.

---

## E4: Connected RAG and Agent

- **Goal:** Build the connected prototype: live source, managed retrieval, tools, agent, approval, feedback.
- **Source:** `04-connected-rag-and-agent.md`
- **Status:** To Do

**Epic AC (main deliverables)**
- [ ] Live GitHub connector cites one live issue; local fallback works; API failure gives a controlled state.
- [ ] Lexical, semantic and hybrid retrieval comparable; changed/deleted records reflected in the index.
- [ ] ≥ 4 narrow tools and one bounded agent returning the shared answer contract.
- [ ] One action that cannot execute without separate approval; approved/edited/rejected/failed outcomes audited.
- [ ] A colleague can ask, inspect sources, send feedback, and approve/reject an action in Streamlit, with the same service exposed via FastAPI.

### B-401: Live read-only GitHub connector with fallback · Status: To Do
- **Story:** As Leo, I want current GitHub issues in answers so that release status is fresh.
- **Source:** 04 › Phase 4
- **Depends on:** E3
- **AC:**
  - [ ] Repository via config; pagination and API errors handled; same contract as local issues.
  - [ ] Access policy applied (API access ≠ employee access); local fallback on failure (EVAL-012).
  - [ ] Token only in `.env`, never in prompts/traces/index; small HTTP client added as direct dependency.
  - [ ] Live source, fallback, rate limits and token boundary in `DECISIONS.md`.

### B-402: Semantic retrieval (Qdrant + local embeddings) · Status: To Do
- **Story:** As Leo, I want paraphrased questions to find the right evidence so that I don't need exact wording.
- **Source:** 04 › Phase 5
- **Depends on:** B-401
- **AC:**
  - [ ] Qdrant local mode with local embeddings (fastembed on Intel Mac, HuggingFace elsewhere; same model).
  - [ ] Role filter applied before candidates are scored.
  - [ ] Chunks keep source ID, type, roles, confidentiality, timestamp, URL.

### B-403: Hybrid retrieval with documented scoring · Status: To Do
- **Story:** As Leo, I want exact IDs and meaning combined so that both "GH-142" and "what's blocking" work.
- **Source:** 04 › Phase 5
- **Depends on:** B-402
- **AC:**
  - [ ] Hybrid mode combines lexical and semantic with a documented scoring strategy.
  - [ ] Lexical baseline preserved unchanged for comparison.

### B-404: Index lifecycle management · Status: To Do
- **Story:** As Leo, I want the index to reflect changes and deletions so that I never get stale or removed data.
- **Source:** 04 › Manage the Index Lifecycle
- **Depends on:** B-402
- **AC:**
  - [ ] Manifest with stable chunk IDs (source + revision); upserts; deleted-source removal.
  - [ ] Visible last-indexed status; full local rebuild path.
  - [ ] EVAL-011 passes (add → retrieve → delete → gone).

### B-405: Compare retrieval modes and choose default · Status: To Do
- **Story:** As the AI PM, I want the default mode chosen from evidence so that it's not chosen on preference.
- **Source:** 04 › Compare Before Choosing
- **Depends on:** B-403, B-404
- **AC:**
  - [ ] All 3 modes run on the same questions: expected evidence found, forbidden absent, latency.
  - [ ] ≥ 2 chunking/retrieval choices compared; simplest supported one kept.
  - [ ] Default mode decision logged.

### B-406: Narrow typed tools · Status: To Do
- **Story:** As the AI PM, I want a few narrow tools so that the agent's inputs, outputs and failures are predictable.
- **Source:** 02 › Tools; 04 › Phase 6
- **Depends on:** B-405
- **AC:**
  - [ ] ≥ 4 typed tools (e.g. knowledge search, work items, project status, source comparison/open_source).
  - [ ] Each tool tested directly with normal, denied, empty and failure inputs (incl. EVAL-008).
  - [ ] No arbitrary SQL, shell, file or web access.

### B-407: One bounded LangChain agent · Status: To Do
- **Story:** As Leo, I want one agent that combines the tools into a cited answer so that I get a usable status.
- **Source:** 02 › Agent; 04 › Phase 6
- **Depends on:** B-406
- **AC:**
  - [ ] Single `create_agent` via `create_chat_model()` (Groq); bounded tool calls; short-term context (EVAL-009).
  - [ ] Returns answer, citations, trace and status (`answered`, `insufficient_evidence`, `forbidden`, error).
  - [ ] Separates evidence, inference and uncertainty; treats retrieved text as untrusted (EVAL-006).
  - [ ] Priority questions answered (EVAL-002, EVAL-003 logic).

### B-408: Citation validation and permission recheck · Status: To Do
- **Story:** As the AI PM, I want every citation validated so that a forbidden or invented source can never appear.
- **Source:** 02 › Retrieval (step 5); 04 › Phase 5
- **Depends on:** B-407
- **AC:**
  - [ ] Every cited ID must come from the permitted result set, otherwise rejected.
  - [ ] Permissions rechecked when a citation is resolved/opened.

### B-409: Action proposal with human approval · Status: To Do
- **Story:** As Leo, I want the assistant to draft a GitHub issue for Finance validation so that I save time, but nothing runs without my approval.
- **Source:** 04 › Add Human Approval for Actions
- **Depends on:** B-407
- **AC:**
  - [ ] Draft → pending → approve/edit/reject flow; exact operation, destination, payload and effect shown.
  - [ ] Approval only via separate UI interaction; retrieved text cannot approve (EVAL-010).
  - [ ] Identity and permissions rechecked before execution; all four outcomes audited.

### B-410: Trust-visible Streamlit and FastAPI experience · Status: To Do
- **Story:** As Leo, I want to see status, sources and warnings so that I can judge whether to trust an answer.
- **Source:** 04 › Phase 7; 02 › API and Interface
- **Depends on:** B-408, B-409
- **AC:**
  - [ ] Shows identity/role, status, retrieval mode, clickable citations, conflict/staleness warnings.
  - [ ] Expandable tool trace and last-indexed status; approval controls separate from chat.
  - [ ] Same application service behind Streamlit and FastAPI; agent logic independent of UI.

### B-411: Minimal feedback control · Status: To Do
- **Story:** As Leo, I want to rate answers so that the team learns where the assistant fails.
- **Source:** 04 › Phase 7
- **Depends on:** B-410
- **AC:**
  - [ ] Useful/not-useful plus optional reason category.
  - [ ] Stores only answer ID, rating, reason, retrieval mode, timestamp; no secrets or full conversations.

---

## E5: Evaluation and Release

- **Goal:** Compare variants, package the product and make an evidence-based release decision.
- **Source:** `05-evaluation-and-release.md`
- **Status:** To Do

**Epic AC (main deliverables)**
- [ ] `deliverables/EVALUATION_REPORT.md` complete: 3 variants, layered results, latency, feedback.
- [ ] Evaluation view in Streamlit; a failed case can be traced to evidence.
- [ ] Containerized product starts from a clean checkout; both interfaces reachable; health endpoint.
- [ ] `deliverables/SHOWCASE.md` complete; final decision in `deliverables/DECISIONS.md`.
- [ ] Zero permission leaks and zero unapproved actions (release blockers).

### B-501: Fix evaluation thresholds · Status: To Do
- **Story:** As the AI PM, I want thresholds fixed before results so that the decision isn't fitted to outcomes.
- **Source:** 05 › Phase 8
- **Depends on:** E4
- **AC:**
  - [ ] All non-blocker thresholds frozen and logged with date before the final run.

### B-502: Add product-specific evaluation cases · Status: To Do
- **Story:** As the AI PM, I want cases for our workflow so that the evaluation reflects Leo's real job.
- **Source:** 05 › Phase 8
- **Depends on:** B-501
- **AC:**
  - [ ] New cases for priority questions, live GitHub, index updates, feedback and approval.
  - [ ] Each with expected and forbidden source IDs and expected behavior.

### B-503: Run comparative evaluation · Status: To Do
- **Story:** As the AI PM, I want all variants compared on the same cases so that the choice is evidence-based.
- **Source:** 05 › Phase 8
- **Depends on:** B-502
- **AC:**
  - [ ] Lexical baseline, semantic+agent, hybrid+agent run on all cases; results in `data/generated/`.
  - [ ] Layered results (evidence, forbidden-absent, tool, citations, abstention, approval, latency, feedback) in `EVALUATION_REPORT.md`.

### B-504: Build evaluation view · Status: To Do
- **Story:** As another group, I want a dashboard so that I can see why one variant was selected.
- **Source:** 05 › Build a Small Evaluation View
- **Depends on:** B-503
- **AC:**
  - [ ] Pass/partial/fail by category, retrieval success per mode, latency per variant, feedback, top failures.
  - [ ] Reads local JSON/CSV under `data/generated/`.

### B-505: Containerize the product · Status: To Do
- **Story:** As a teammate, I want to start the product from the README so that the demo runs anywhere.
- **Source:** 05 › Phase 9
- **Depends on:** B-503
- **AC:**
  - [ ] Clean-checkout start with documented commands; Streamlit and FastAPI ports exposed.
  - [ ] Secrets outside image; GitHub fallback preserved; index/feedback paths explicit.
  - [ ] Health endpoint that does not call the model.

### B-506: Final security and privacy review · Status: To Do
- **Story:** As the AI PM, I want a final review so that no credentials, caches or personal data are presented.
- **Source:** 05 › Final Review
- **Depends on:** B-505
- **AC:**
  - [ ] Correctness, security, privacy, maintainability and docs reviewed; claims verified by a human.
  - [ ] No credentials, local caches, generated indexes or personal data in the repository (AC-S1).

### B-507: Showcase and demo run-through · Status: To Do
- **Story:** As the AI PM, I want a rehearsed demo so that the audience sees grounded answers and safety boundaries.
- **Source:** 05 › Phase 10
- **Depends on:** B-504, B-506
- **AC:**
  - [ ] `SHOWCASE.md` complete.
  - [ ] All 7 demo steps run once end to end (problem, multi-source answer, citations/trace, refusal/injection, approval, variant comparison, recommendation).

### B-508: Release recommendation · Status: To Do
- **Story:** As the AI PM, I want a release recommendation that follows the evidence so that the decision is defensible.
- **Source:** 05 › Phase 10
- **Depends on:** B-507
- **AC:**
  - [ ] One of: demonstrate / demonstrate with explicit limitations / do not demonstrate yet.
  - [ ] Final entry in `DECISIONS.md` citing evaluation evidence and remaining risks.

### B-509: Optional extensions · Status: Optional
- **Story:** As the AI PM, I want 1–2 extensions that address an observed limitation so that improvements are evidence-driven.
- **Source:** 05 › Optional Extensions
- **Depends on:** B-508
- **AC:**
  - [ ] Extension chosen from an observed failure; baseline recorded; before/after evidence shown.
