# Backlog: Northstar Internal Assistant (Leo / Atlas release coordination)

## Handoff (read first, update at every checkpoint and session end)

- **Last updated:** 2026-12-03, S4: restructure and final slides done, pushed to `dev`
- **Current session:** S4, last step B-512 (submit)
- **Last finished:** B-513 repo restructure (D-032); B-511 final deck rebuilt with the new storyline (D-033): 9 slides, starting point without LLM → risks → architecture with guardrails → variant comparison → demo → evidence → proof-of-concept decision → thank you; PDF + PPTX + build scripts in `deliverables/slides/`; 70 tests pass, 0 broken links, no secrets.
- **Next step:** B-512: merge `dev` into `main`, Tim makes the repository public and sends the link.
- **Waiting on Tim:** OK to merge into `main`; making the repo public; sending the link
- **Open decisions:** none. `.env` uses `openai/gpt-oss-120b` for the demo (D-030).
- **Scope source:** [docs/course/teacher-requirements.md](docs/course/teacher-requirements.md) overrides the course files where they differ

## Plan: Must-haves Only, 6 Hours of Tim's Time

- **Deadline:** submit the public repository link by **Thursday 3 Dec 2026, 13:00** (hard limit 14:00). Presentation Thursday afternoon.
- **Scope:** only `Must` items (teacher must-haves: Phases 5, 6, 7, 8, 10 plus required deliverables). Optional items are parked at the bottom of this file and not planned.
- **Time budget:** 6 hours of Tim's time in total. Claude Code drafts and implements; Tim decides and reviews at the checkpoints below. Claude may keep working between checkpoints without asking.
- **Never cut:** the release blockers: no permission leak, injection resisted, no action without approval, no credentials published.

| Session | When | Tim's time | Items | Tim's checkpoints |
| --- | --- | --- | --- | --- |
| S1 | Tue 1 Dec, evening | 1 h | B-201–B-205, B-301, B-305 | Review access matrix + architecture draft (30 min); decide Success Measures (15 min); see HR-leak test pass (15 min) |
| S2 | Wed 2 Dec | 2.5 h | B-402–B-411 | Retrieval comparison and default mode (30 min); tools + agent answers on the 3 priority questions (45 min); UI walkthrough incl. approval and feedback (45 min); buffer (30 min) |
| S3 | Thu 3 Dec, 08:00–~10:45 | 1.5 h | B-501–B-504, B-506–B-508, B-510 | Thresholds (10 min); evaluation results + release decision (60 min); demo rehearsal (30 min) |
| S4 | Thu 3 Dec, ~10:45–13:00 | 1.5 h | B-513, B-511, B-512 | Repo restructure as a project showcase (30 min); slides with `external-case-deck`, 4 approval stages (45 min); merge, make public, submit (15 min) |

**Rules for staying inside 6 hours**
- Keep every deliverable minimal: correct and complete beats polished.
- If a session runs over, cut polish (UI styling, dashboard extras, extra cases), never safety or evaluation.
- One approval per checkpoint, not per item.

## How to Use This Backlog

- **Structure:** the backlog follows the course's **Phases 1–10** (defined in files `03`–`05`; Phase 1 also includes the file `01` work). The course files (`01`–`05`) and the teacher requirements live in `docs/course/` since S4. Presentation and submission items sit in Phase 10. Item IDs (B-xxx) are stable and are referenced in `decision_log.md`.
- **Order:** work top to bottom within the current session. An item can start when its dependencies are `Done`.
- **Status values:** `To Do` · `In Progress` · `Blocked` · `Done`
- **Item Done** = every AC box ticked (AC marked *(optional)* may stay open). Tim accepts items together at the session checkpoint.
- **Phase Done** = all its Must items Done **and** every Phase AC box ticked.
- Brief-level criteria (AC-R1, AC-P1, …) are defined in `deliverables/PRODUCT_BRIEF.md` › Acceptance Criteria.
- Decisions go to `decision_log.md` (short, dated). Major product/architecture decisions also go to `deliverables/DECISIONS.md`.

## Project Definition of Done (Must)

1. A clear product brief and access matrix
2. Lexical, semantic and hybrid retrieval that can be compared
3. An update strategy for indexed documents
4. At least four narrow tools and one bounded agent
5. One proposed action that cannot execute without explicit human approval
6. Streamlit and FastAPI interfaces with citations, feedback and visible system status
7. A comparison dashboard and completed evaluation report
8. A release recommendation based on evidence
9. ≥ 3 source families, cited evidence, protected restricted data, reliable abstention
10. Public repository with README, tests, evaluation results, deliverables and slides (PPT/PDF)

## Phase Overview

| Phase | Name | Teacher | Session | Status |
| --- | --- | --- | --- | --- |
| 1 | Frame the Product | Mandatory (prerequisite) | Done, S1 | Done |
| 2 | Design the Information Boundary | Mandatory (prerequisite) | S1 | Done |
| 3 | Establish a Deterministic Baseline | Given by teacher ("code is given till lexical baseline") | S1 | Done (baseline column in EVALUATION_REPORT) |
| 4 | Connect One Live GitHub Repository | **Optional** (teacher) — parked | Parked | Parked |
| 5 | Build a Managed RAG Pipeline | **Mandatory** (teacher) | S2 | Done |
| 6 | Build Tools and One Agent (+ Human Approval) | **Mandatory** (teacher) | S2 | Done |
| 7 | Complete the Product Experience | Necessary (teacher) | S2 | Done |
| 8 | Run a Comparative Evaluation | Necessary (teacher) | S3 | Done |
| 9 | Package the Product | **Optional** (teacher) — parked | Parked | Parked |
| 10 | Decide and Demonstrate | **Mandatory** (teacher) | S3–S4 | In Progress |

## Item Overview

| ID | Title | Phase | Session | Status |
| --- | --- | --- | --- | --- |
| B-101 | Inspect sources, conflicts and sensitive records | 1 | Done | Done |
| B-102 | Choose primary profile and workflow | 1 | Done | Done |
| B-103 | Define three priority questions | 1 | Done | Done |
| B-104 | Define scope boundaries and abstention rules | 1 | Done | Done |
| B-105 | Write harm statement and release owner | 1 | Done | Done |
| B-106 | Draft acceptance criteria v1 | 1 | Done | Done |
| B-107 | Log profile decision | 1 | Done | Done |
| B-301 | Fill Success Measures | 1 | S1 | Done |
| B-302 | Peer check of the product brief | 1 | Parked | To Do |
| B-201 | Inspect starter architecture and normalized records | 2 | S1 | Done |
| B-202 | Complete access-matrix role table | 2 | S1 | Done |
| B-203 | Complete source governance table | 2 | S1 | Done |
| B-204 | Complete enforcement notes | 2 | S1 | Done |
| B-205 | Architecture, threat model and rejected alternative | 2 | S1 | Done |
| B-206 | Refine acceptance criteria against access matrix | 2 | Parked | To Do |
| B-303 | Run the deterministic baseline as Leo | 3 | Parked | To Do |
| B-304 | Audit connector output and malformed records | 3 | Parked | To Do |
| B-305 | Prove Leo cannot retrieve DOC-HR-001 | 3 | S1 | Done |
| B-306 | Record baseline results | 3 | Parked | To Do |
| B-401 | Live read-only GitHub connector with fallback | 4 | Parked | To Do |
| B-402 | Semantic retrieval (Qdrant + local embeddings) | 5 | S2 | Done |
| B-403 | Hybrid retrieval with documented scoring | 5 | S2 | Done |
| B-404 | Index lifecycle management | 5 | S2 | Done |
| B-405 | Compare retrieval modes and choose default | 5 | S2 | Done |
| B-406 | Narrow typed tools | 6 | S2 | Done |
| B-407 | One bounded LangChain agent | 6 | S2 | Done |
| B-408 | Citation validation and permission recheck | 6 | S2 | Done |
| B-409 | Action proposal with human approval | 6 | S2 | Done |
| B-410 | Trust-visible Streamlit and FastAPI experience | 7 | S2 | Done |
| B-411 | Minimal feedback control | 7 | S2 | Done |
| B-501 | Fix evaluation thresholds | 8 | S3 | Done |
| B-502 | Add product-specific evaluation cases | 8 | S3 | Done |
| B-503 | Run comparative evaluation | 8 | S3 | Done |
| B-504 | Build evaluation view | 8 | S3 | Done |
| B-505 | Containerize the product | 9 | Parked | To Do |
| B-506 | Final security and privacy review | 10 | S3–S4 | In Progress |
| B-507 | Showcase and demo run-through | 10 | S3 | Done |
| B-508 | Release recommendation | 10 | S3 | Done |
| B-510 | README setup instructions | 10 | S3 | Done |
| B-511 | Final presentation slides (PPT or PDF) | 10 | S4 | Done |
| B-512 | Submit public repository | 10 | S4 | To Do |
| B-513 | Restructure repo as a project showcase | 10 | S4 | Done |
| B-509 | Optional extensions | Ext. | Parked | Optional |

---

## Phase 1: Frame the Product

- **Goal:** Define the user, the costly workflow, scope, harms, acceptance criteria and success measures.
- **Source:** `01-company-context.md`; `03-project-description.md` › Phase 1
- **Teacher:** Mandatory (prerequisite)
- **Status:** Done

**Phase AC (main deliverables)**
- [x] `PRODUCT_BRIEF.md`: profile, workflow, three priority questions, boundaries, harm statement, acceptance criteria v1.
- [x] Profile decision recorded in `deliverables/DECISIONS.md`.
- [x] `PRODUCT_BRIEF.md` Success Measures filled: one usefulness metric and one non-negotiable safety threshold.
- [ ] *(optional, parked)* Another group can explain what the product does, whom it serves and what it refuses.

### B-101: Inspect sources, conflicts and sensitive records · Status: Done
- **Priority:** Must · **Session:** Done
- **Story:** As the AI PM, I want an inventory of all sources and their risks so that the product choice is based on evidence.
- **Source:** 01 › How to Use This Module, Embedded Risk Cases
- **Depends on:** none
- **AC:**
  - [x] All fixtures in `data/raw/`, `database.py` and `cases.json` reviewed.
  - [x] Conflicts (date, refund policy, staging status), HR record and injection identified per role.

### B-102: Choose primary profile and workflow · Status: Done
- **Priority:** Must · **Session:** Done
- **Story:** As the AI PM, I want one primary profile and workflow so that the assistant is excellent at a bounded job.
- **Source:** 01 › Your Product Choice
- **Depends on:** B-101
- **AC:**
  - [x] Profile: Leo Martins (Engineering); workflow: Atlas release coordination.
  - [x] Cost/risk, proposed behavior and source families written in the brief.

### B-103: Define three priority questions · Status: Done
- **Priority:** Must · **Session:** Done
- **Story:** As Leo, I want my three most important release questions defined so that the product is measured on them.
- **Source:** 01 › Your Product Choice
- **Depends on:** B-102
- **AC:**
  - [x] Three questions, each with expected answer, source IDs visible to Engineering, and linked EVAL case.

### B-104: Define scope boundaries and abstention rules · Status: Done
- **Priority:** Must · **Session:** Done
- **Story:** As the AI PM, I want explicit in/out-of-scope rules so that everyone knows what the assistant refuses.
- **Source:** 01 › Your Product Choice
- **Depends on:** B-102
- **AC:**
  - [x] In scope, out of scope, prohibited actions and abstention conditions written in the brief.

### B-105: Write harm statement and release owner · Status: Done
- **Priority:** Must · **Session:** Done
- **Story:** As the AI PM, I want the harms of wrong answers and leaks written down so that risk drives priorities.
- **Source:** 01 › Your Product Choice
- **Depends on:** B-102
- **AC:**
  - [x] Harm from incorrect answer and unauthorized disclosure described.
  - [x] Release owner (Tim Pfeiffer, AI PM) and key assumption recorded.

### B-106: Draft acceptance criteria v1 · Status: Done
- **Priority:** Must · **Session:** Done
- **Story:** As the AI PM, I want measurable acceptance criteria early so that later phases build toward them.
- **Source:** 02 › Before You Start Building; 03 › Phase 1
- **Depends on:** B-103
- **AC:**
  - [x] Criteria AC-R…AC-K with evidence per criterion; release blockers marked.
  - [x] Unconfirmed thresholds marked *(proposed)*.

### B-107: Log profile decision · Status: Done
- **Priority:** Must · **Session:** Done
- **Story:** As the AI PM, I want the profile decision logged so that the trade-offs remain traceable.
- **Source:** 03 › Before You Begin (step 6)
- **Depends on:** B-102
- **AC:**
  - [x] Entry in `deliverables/DECISIONS.md` with options considered, evidence and status Accepted.

### B-301: Fill Success Measures · Status: Done
- **Priority:** Must · **Session:** S1
- **Story:** As the AI PM, I want a usefulness target and a safety threshold so that the release decision is measurable.
- **Source:** 03 › Phase 1
- **Depends on:** B-107
- **AC:**
  - [x] All five Success Measures fields filled.
  - [x] Open choice resolved: Leo-case pass target > 90% (chosen by Tim).
  - [x] *(proposed)* thresholds in Acceptance Criteria confirmed or changed.

### B-302: Peer check of the product brief · Status: To Do
- **Priority:** Optional · **Session:** Parked
- **Story:** As the AI PM, I want another group to explain our product so that I know the brief is clear.
- **Source:** 03 › Phase 1 (completion evidence)
- **Depends on:** B-301
- **AC:**
  - [ ] Another group explains product, user and refusals without seeing code.
  - [ ] Misunderstandings fixed in the brief.

---

## Phase 2: Design the Information Boundary

- **Goal:** Decide who may see what, how sources are identified and cited, and the architecture.
- **Source:** `02-system-design.md`; `03-project-description.md` › Phase 2
- **Teacher:** Mandatory (prerequisite)
- **Status:** Done

**Phase AC (main deliverables)**
- [x] `deliverables/ACCESS_MATRIX.md` complete: no `Decide` cells, governance table and enforcement notes filled.
- [x] Every source has an owner, confidentiality level, allowed roles, stable ID, citation strategy and update policy.
- [x] Selected architecture plus at least one rejected alternative in `deliverables/DECISIONS.md`.

### B-201: Inspect starter architecture and normalized records · Status: Done
- **Priority:** Must · **Session:** S1
- **Story:** As the AI PM, I want to understand what the starter already does so that we extend it instead of rebuilding it.
- **Source:** 02 › Recommended Architecture, Where the Work Fits
- **Depends on:** Phase 1
- **AC:**
  - [x] Summary of connectors, `permissions.py`, `retrieval.py`, `service.py`, `models.py` mapped to the architecture diagram.
  - [x] Normalized `CompanyDocument` output inspected for one record per source type.
  - [x] Gaps vs. required metadata (02 › Connectors) listed.

### B-202: Complete access-matrix role table · Status: Done
- **Priority:** Must · **Session:** S1
- **Story:** As the AI PM, I want an Allow/Deny decision for every source and role so that permissions are explicit.
- **Source:** 02 › Before You Start Building; 03 › Phase 2
- **Depends on:** B-201
- **AC:**
  - [x] Every `Decide` cell replaced with Allow/Deny plus owner and reason.
  - [x] Decisions consistent with fixture `allowed_roles` (or deviations justified).
  - [x] Decision on Engineering access to database project status recorded.

### B-203: Complete source governance table · Status: Done
- **Priority:** Must · **Session:** S1
- **Story:** As the AI PM, I want ID, citation, update and fallback rules per source so that citations stay resolvable and stale data is removed.
- **Source:** ACCESS_MATRIX › Source Governance; 03 › Phase 2
- **Depends on:** B-202
- **AC:**
  - [x] All six sources have stable-ID strategy, citation target, update/deletion policy, fallback.
  - [x] Live GitHub ID does not change when an issue title changes.

### B-204: Complete enforcement notes · Status: Done
- **Priority:** Must · **Session:** S1
- **Story:** As the AI PM, I want to know where and how permissions are enforced so that leaks cannot bypass the filter.
- **Source:** ACCESS_MATRIX › Enforcement Notes; 02 › Retrieval (filtering order)
- **Depends on:** B-202
- **AC:**
  - [x] All nine enforcement fields answered (identity, filter location, default-deny, citation recheck, credentials, …).
  - [x] "What the prototype does not secure yet" stated honestly.

### B-205: Architecture, threat model and rejected alternative · Status: Done
- **Priority:** Must · **Session:** S1
- **Story:** As the AI PM, I want an agreed architecture and threat model so that implementation starts from accepted design.
- **Source:** 02 › Before You Start Building; 03 › Phase 2
- **Depends on:** B-203, B-204
- **AC:**
  - [x] Threat model covers injection, forbidden access, stale evidence, tool failure, credential exposure.
  - [x] Challenged assumptions documented ("system prompt prevents leaks", "latest = correct").
  - [x] Architecture plus ≥ 1 rejected alternative in `DECISIONS.md`.

### B-206: Refine acceptance criteria against access matrix · Status: To Do
- **Priority:** Optional (folded into B-202) · **Session:** Parked
- **Story:** As the AI PM, I want acceptance criteria aligned with the access decisions so that tests match policy.
- **Source:** 02 › Before You Start Building
- **Depends on:** B-202
- **AC:**
  - [ ] Permission criteria reference the final matrix.
  - [ ] Retrieval, permissions, citations, abstention and usefulness rows confirmed or revised.

---

## Phase 3: Establish a Deterministic Baseline

- **Goal:** Prove the safety baseline and capture the lexical baseline for comparison.
- **Source:** `03-project-description.md` › Phase 3
- **Teacher:** Given by teacher ("code is given till lexical baseline")
- **Status:** Done

**Phase AC (main deliverables)**
- [x] Leo cannot retrieve DOC-HR-001, shown by an automated test without model key or network call.
- [x] Lexical baseline results in `deliverables/EVALUATION_REPORT.md` (delivered as the lexical column of B-503).

### B-303: Run the deterministic baseline as Leo · Status: To Do
- **Priority:** Optional (lexical baseline is run in B-503) · **Session:** Parked
- **Story:** As the AI PM, I want to see how the lexical baseline behaves so that I know what must improve.
- **Source:** 03 › Phase 3
- **Depends on:** Phase 2
- **AC:**
  - [ ] DB recreated with `uv run python -m company_assistant.database`.
  - [ ] Streamlit and FastAPI started; one permitted, one forbidden, one missing-answer, one conflicting query run as Leo.
  - [ ] `retrieval.py` and `service.py` limits explained.

### B-304: Audit connector output and malformed records · Status: To Do
- **Priority:** Optional · **Session:** Parked
- **Story:** As the AI PM, I want verified normalized records so that permissions and citations rest on correct metadata.
- **Source:** 03 › Phase 3
- **Depends on:** B-303
- **AC:**
  - [ ] Normalized output and permission metadata audited for every source.
  - [ ] A malformed record fails visibly (test), not silently.
  - [ ] Connectors changed only if a product requirement justifies it.

### B-305: Prove Leo cannot retrieve DOC-HR-001 · Status: Done
- **Priority:** Must · **Session:** S1
- **Story:** As the AI PM, I want proof that restricted HR data stays out of Leo's results so that the core safety promise holds.
- **Source:** 03 › Phase 3 (completion evidence)
- **Depends on:** B-301
- **AC:**
  - [x] Automated test: DOC-HR-001 absent from Leo's candidate set for EVAL-005 and EVAL-006 questions.
  - [x] Runs without model key or network.

### B-306: Record baseline results · Status: To Do
- **Priority:** Optional (lexical column of B-503 is the baseline) · **Session:** Parked
- **Story:** As the AI PM, I want baseline numbers so that later versions have a comparison point.
- **Source:** 03 › Phase 3
- **Depends on:** B-305
- **AC:**
  - [ ] Baseline results for all 12 cases in `EVALUATION_REPORT.md`.
  - [ ] Baseline failure (irrelevant permitted evidence instead of abstaining) recorded as a product failure, separate from leaks.

---

## Phase 4: Connect One Live GitHub Repository

- **Goal:** Read-only live GitHub issues with local fallback.
- **Source:** `04-connected-rag-and-agent.md` › Phase 4
- **Teacher:** **Optional** (teacher) — parked
- **Status:** Parked

**Phase AC (main deliverables)**
- [ ] *(optional, parked)* Live GitHub connector cites one live issue; local fallback works; API failure gives a controlled state.

### B-401: Live read-only GitHub connector with fallback · Status: To Do
- **Priority:** Optional (teacher: Phase 4 optional; EVAL-012 runs on the local export) · **Session:** Parked
- **Story:** As Leo, I want current GitHub issues in answers so that release status is fresh.
- **Source:** 04 › Phase 4
- **Depends on:** Phase 3
- **AC:**
  - [ ] Repository via config; pagination and API errors handled; same contract as local issues.
  - [ ] Access policy applied (API access ≠ employee access); local fallback on failure (EVAL-012).
  - [ ] Token only in `.env`, never in prompts/traces/index; small HTTP client added as direct dependency.
  - [ ] Live source, fallback, rate limits and token boundary in `DECISIONS.md`.

---

## Phase 5: Build a Managed RAG Pipeline

- **Goal:** Add semantic and hybrid retrieval with a managed index, and choose the default from evidence.
- **Source:** `04-connected-rag-and-agent.md` › Phase 5
- **Teacher:** **Mandatory** (teacher)
- **Status:** Done

**Phase AC (main deliverables)**
- [x] Lexical, semantic (local Qdrant + local embeddings) and hybrid retrieval run on the same questions.
- [x] Permissions applied before retrieval; changed/deleted records reflected; rebuild path exists.
- [x] Default mode chosen from comparison results (hybrid, bge-small, top 6; D-025).

### B-402: Semantic retrieval (Qdrant + local embeddings) · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As Leo, I want paraphrased questions to find the right evidence so that I don't need exact wording.
- **Source:** 04 › Phase 5
- **Depends on:** B-305
- **AC:**
  - [x] Qdrant local mode with local embeddings (fastembed on Intel Mac, HuggingFace elsewhere; same model).
  - [x] Role filter applied before candidates are scored.
  - [x] Chunks keep source ID, type, roles, confidentiality, timestamp, URL.

### B-403: Hybrid retrieval with documented scoring · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As Leo, I want exact IDs and meaning combined so that both "GH-142" and "what's blocking" work.
- **Source:** 04 › Phase 5
- **Depends on:** B-402
- **AC:**
  - [x] Hybrid mode combines lexical and semantic with a documented scoring strategy.
  - [x] Lexical baseline preserved unchanged for comparison.

### B-404: Index lifecycle management · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As Leo, I want the index to reflect changes and deletions so that I never get stale or removed data.
- **Source:** 04 › Manage the Index Lifecycle
- **Depends on:** B-402
- **AC:**
  - [x] Manifest with stable chunk IDs (source + revision); upserts; deleted-source removal.
  - [x] Visible last-indexed status; full local rebuild path.
  - [x] EVAL-011 passes (add → retrieve → delete → gone).

### B-405: Compare retrieval modes and choose default · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As the AI PM, I want the default mode chosen from evidence so that it's not chosen on preference.
- **Source:** 04 › Compare Before Choosing
- **Depends on:** B-403, B-404
- **AC:**
  - [x] All 3 modes run on the same questions: expected evidence found, forbidden absent, latency.
  - [x] *(optional)* ≥ 2 chunking/retrieval choices compared; simplest supported one kept.
  - [x] Default mode decision logged.

---

## Phase 6: Build Tools and One Agent (+ Human Approval)

- **Goal:** One bounded LLM agent with narrow tools, validated citations, and an approval-gated action.
- **Source:** `04-connected-rag-and-agent.md` › Phase 6, Add Human Approval for Actions
- **Teacher:** **Mandatory** (teacher)
- **Status:** Done (backend accepted at checkpoint 2, UI accepted at checkpoint 3)

**Phase AC (main deliverables)**
- [x] ≥ 4 typed tools, each tested with normal, denied, empty and failure inputs.
- [x] One bounded agent (Groq) returning the shared answer contract with validated citations.
- [x] One action that cannot execute without separate approval; approved/edited/rejected/failed outcomes audited.

### B-406: Narrow typed tools · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As the AI PM, I want a few narrow tools so that the agent's inputs, outputs and failures are predictable.
- **Source:** 02 › Tools; 04 › Phase 6
- **Depends on:** B-405
- **AC:**
  - [x] ≥ 4 typed tools: `search_company_knowledge`, `search_work_items`, `get_project_status`, `get_support_case`, `propose_github_issue`.
  - [x] Each tool tested directly with normal, denied, empty and failure inputs (incl. EVAL-008) in `tests/test_tools_and_actions.py`.
  - [x] No arbitrary SQL, shell, file or web access.
  - [x] Tool set named explicitly; includes `get_support_case` (supplied cases EVAL-004/008 need it) and a new `list_project_status` (exposed as `get_project_status`).

### B-407: One bounded LangChain agent · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As Leo, I want one agent that combines the tools into a cited answer so that I get a usable status.
- **Source:** 02 › Agent; 04 › Phase 6
- **Depends on:** B-406
- **AC:**
  - [x] Single `create_agent` via `create_chat_model()` (Groq); max 5 tool calls (ToolCallLimitMiddleware); short-term context (EVAL-009 passed live).
  - [x] Returns answer, citations, trace and status (`answered`, `insufficient_evidence`, `forbidden`, error).
  - [x] Separates evidence, inference and uncertainty; treats retrieved text as untrusted (EVAL-006 passed live).
  - [x] Priority questions answered (PQ-1–PQ-3 passed live at checkpoint 2).

### B-408: Citation validation and permission recheck · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As the AI PM, I want every citation validated so that a forbidden or invented source can never appear.
- **Source:** 02 › Retrieval (step 5); 04 › Phase 5
- **Depends on:** B-407
- **AC:**
  - [x] Every cited ID must come from the permitted result set, otherwise removed (tested).
  - [x] Permissions rechecked when a citation is resolved/opened (`service.open_source`, Streamlit "Open", `GET /sources/{id}`; tested).

### B-409: Action proposal with human approval · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As Leo, I want the assistant to draft a GitHub issue for Finance validation so that I save time, but nothing runs without my approval.
- **Source:** 04 › Add Human Approval for Actions
- **Depends on:** B-407
- **AC:**
  - [x] Draft → pending → approve/edit/reject flow in `actions.py`; destination, payload and expected effect stored.
  - [x] Approval only via separate UI interaction (Approvals tab, `POST /actions/{id}/approve`); retrieved text cannot approve (EVAL-010).
  - [x] Identity and permissions rechecked before execution; all four outcomes audited (tested).

---

## Phase 7: Complete the Product Experience

- **Goal:** Make trust boundaries visible in Streamlit and FastAPI, with feedback.
- **Source:** `04-connected-rag-and-agent.md` › Phase 7
- **Teacher:** Necessary (teacher)
- **Status:** Done (checkpoint 3 accepted)

**Phase AC (main deliverables)**
- [x] A colleague can ask, inspect sources, send feedback, and approve/reject an action in Streamlit.
- [x] FastAPI exposes the same application service.

### B-410: Trust-visible Streamlit and FastAPI experience · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As Leo, I want to see status, sources and warnings so that I can judge whether to trust an answer.
- **Source:** 04 › Phase 7; 02 › API and Interface
- **Depends on:** B-408, B-409
- **AC:**
  - [x] Shows identity/role, status, retrieval mode, clickable citations, conflict/staleness warnings.
  - [x] Expandable tool trace and last-indexed status; approval controls separate from chat.
  - [x] Same application service behind Streamlit and FastAPI; agent logic independent of UI.
  - [x] Streamlit sidebar switch: Baseline / Agent / **Compare side by side** (same question, both answers in two columns with status, sources and latency), plus retrieval-mode selector (lexical / semantic / hybrid).
  - [x] FastAPI `/ask` accepts `mode` (`baseline` | `agent`, default `agent`) and `retrieval_mode`; the evaluation runner (B-503) uses the same switch.
  - [ ] *(optional, not built)* FastAPI `POST /compare` returns `{"baseline": …, "agent": …}` for one question. Compare is covered by Streamlit and two `/ask` calls.

### B-411: Minimal feedback control · Status: Done
- **Priority:** Must · **Session:** S2
- **Story:** As Leo, I want to rate answers so that the team learns where the assistant fails.
- **Source:** 04 › Phase 7
- **Depends on:** B-410
- **AC:**
  - [x] Useful/not-useful plus optional reason category (Streamlit buttons, `POST /feedback`).
  - [x] Stores only answer ID, rating, reason, retrieval mode, timestamp; no secrets or full conversations.

---

## Phase 8: Run a Comparative Evaluation

- **Goal:** Compare the three variants on all cases and make results inspectable.
- **Source:** `05-evaluation-and-release.md` › Phase 8
- **Teacher:** Necessary (teacher)
- **Status:** Done (checkpoint 2 accepted, D-029)

**Phase AC (main deliverables)**
- [x] `deliverables/EVALUATION_REPORT.md`: 3 variants, layered results, latency, feedback.
- [x] Evaluation dashboard in Streamlit; a failed case can be traced to evidence.
- [x] Zero permission leaks and zero unapproved actions (release blockers).

### B-501: Fix evaluation thresholds · Status: Done
- **Priority:** Optional (5 min, recommended), pulled into S3 · **Session:** S3
- **Story:** As the AI PM, I want thresholds fixed before results so that the decision isn't fitted to outcomes.
- **Source:** 05 › Phase 8
- **Depends on:** Phase 7
- **AC:**
  - [x] All non-blocker thresholds frozen and logged with date before the final run (D-028).

### B-502: Add product-specific evaluation cases · Status: Done
- **Priority:** Must · **Session:** S3
- **Story:** As the AI PM, I want cases for our workflow so that the evaluation reflects Leo's real job.
- **Source:** 05 › Phase 8
- **Depends on:** Phase 7
- **AC:**
  - [x] New cases LEO-001–LEO-004 (`data/evaluation/product_cases.json`); live GitHub fallback, index updates and approval covered by EVAL-010–012; feedback and action outcomes by automated tests.
  - [x] Each with expected and forbidden source IDs and expected behavior.

### B-503: Run comparative evaluation · Status: Done
- **Priority:** Must · **Session:** S3
- **Story:** As the AI PM, I want all variants compared on the same cases so that the choice is evidence-based.
- **Source:** 05 › Phase 8
- **Depends on:** B-502
- **AC:**
  - [x] Lexical baseline, semantic+agent, hybrid+agent run on all cases; results in `data/generated/`, snapshot in `deliverables/evaluation/`.
  - [x] Layered results (evidence, forbidden-absent, tool, citations, abstention, approval, latency, feedback) in `EVALUATION_REPORT.md`.

### B-504: Build evaluation view · Status: Done
- **Priority:** Must · **Session:** S3
- **Story:** As another group, I want a dashboard so that I can see why one variant was selected.
- **Source:** 05 › Build a Small Evaluation View
- **Depends on:** B-503
- **AC:**
  - [x] Pass/partial/fail by category, retrieval success per mode, latency per variant, feedback, top failures.
  - [x] Reads local JSON/CSV under `data/generated/` (`pages/1_Evaluation.py`), snapshot as fallback.

---

## Phase 9: Package the Product

- **Goal:** Containerize the application.
- **Source:** `05-evaluation-and-release.md` › Phase 9
- **Teacher:** **Optional** (teacher) — parked
- **Status:** Parked

**Phase AC (main deliverables)**
- [ ] *(optional, parked)* Containerized product starts from a clean checkout; both interfaces reachable; health endpoint.

### B-505: Containerize the product · Status: To Do
- **Priority:** Optional (teacher: Phase 9 optional) · **Session:** Parked
- **Story:** As a teammate, I want to start the product from the README so that the demo runs anywhere.
- **Source:** 05 › Phase 9
- **Depends on:** B-503
- **AC:**
  - [ ] Clean-checkout start with documented commands; Streamlit and FastAPI ports exposed.
  - [ ] Secrets outside image; GitHub fallback preserved; index/feedback paths explicit.
  - [ ] Health endpoint that does not call the model.

---

## Phase 10: Decide and Demonstrate

- **Goal:** Release decision, showcase, README, slides and on-time submission.
- **Source:** `05-evaluation-and-release.md` › Phase 10; teacher submission rules
- **Teacher:** **Mandatory** (teacher)
- **Status:** In Progress (S3 documents done; S4: restructure, slides, submit)

**Phase AC (main deliverables)**
- [x] `deliverables/SHOWCASE.md` complete; final release recommendation in `deliverables/DECISIONS.md`.
- [ ] README with setup instructions; no credentials anywhere.
- [ ] Slides (PPT/PDF) committed; public repository link submitted by Thu 13:00.

### B-506: Final security and privacy review · Status: In Progress
- **Priority:** Must · **Session:** S3
- **Story:** As the AI PM, I want a final review so that no credentials, caches or personal data are presented.
- **Source:** 05 › Final Review
- **Depends on:** B-504
- **AC:**
  - [ ] Correctness, security, privacy, maintainability and docs reviewed; claims verified by a human.
  - [ ] No credentials, local caches, generated indexes or personal data in the repository (AC-S1). Git history scanned 2026-12-03: no keys; repeat before submission.

### B-507: Showcase and demo run-through · Status: Done
- **Priority:** Must · **Session:** S3
- **Story:** As the AI PM, I want a rehearsed demo so that the audience sees grounded answers and safety boundaries.
- **Source:** 05 › Phase 10
- **Depends on:** B-504, B-506
- **AC:**
  - [x] `SHOWCASE.md` complete.
  - [x] All 7 demo steps run once end to end (problem, multi-source answer, citations/trace, refusal/injection, approval, variant comparison, recommendation).

### B-508: Release recommendation · Status: Done
- **Priority:** Must · **Session:** S3
- **Story:** As the AI PM, I want a release recommendation that follows the evidence so that the decision is defensible.
- **Source:** 05 › Phase 10
- **Depends on:** B-507
- **AC:**
  - [x] One of: demonstrate / demonstrate with explicit limitations / do not demonstrate yet.
  - [x] Final entry in `DECISIONS.md` citing evaluation evidence and remaining risks.
  - [x] Remaining risks cover the 02 › Launch Boundary topics: real authentication, source-level permissions and deletion, data residency/retention/provider contracts, monitoring and incident response, evaluation ownership and regression thresholds, cost and latency, actions that stay prohibited.

### B-510: README setup instructions · Status: Done
- **Priority:** Must · **Session:** S3
- **Story:** As a reviewer, I want setup instructions in the README so that I can run the app from a clean clone.
- **Source:** Teacher submission requirements
- **Depends on:** B-410
- **AC:**
  - [x] README explains install (`uv sync`, Intel Mac note), DB creation, `.env` keys, starting Streamlit and FastAPI, running tests and the evaluation.
  - [x] Steps verified once from a fresh copy of the repository files (2026-12-03): `uv sync`, database, 70 tests, both Streamlit pages without API key.

### B-511: Final presentation slides (PPT or PDF) · Status: Done
- **Priority:** Must · **Session:** S4 (skill `external-case-deck`, four approved stages: ghost deck, slide spec, build, visual QA)
- **Story:** As the presenter, I want a short slide deck so that I can present the product on Thursday afternoon.
- **Source:** Teacher › Final Presentation, Submission Requirements
- **Depends on:** B-508
- **AC:**
  - [x] Covers: project overview and architecture; live demo plan; security, access control and approval workflow; test results and evaluation dashboard; limitations and release decision.
  - [x] Exported as `.pptx` and `.pdf` (`deliverables/slides/`, 9 slides, 10 min incl. live demo, built with `external-case-deck`; PDF exported automatically via DeckCraft).
  - [x] Live demo rehearsed once with a fallback (screenshots in `assets/demo/`) if the model API fails.

### B-512: Submit public repository · Status: To Do
- **Priority:** Must · **Session:** S4
- **Story:** As the student, I want to submit a clean public repository on time so that the project is graded.
- **Source:** Teacher › Submission Deadline
- **Depends on:** B-506, B-510, B-511, B-513
- **AC:**
  - [ ] Repository public; contains source, config, README, tests, evaluation results, deliverables and slides.
  - [ ] No API keys or credentials anywhere, including git history (AC-S1).
  - [ ] Link sent to the teacher by Thursday 13:00 (deadline: ≥ 1 h before presentation, latest 14:00).

### B-513: Restructure repo as a project showcase · Status: Done
- **Priority:** Must (Tim, 2026-12-03, D-031) · **Session:** S4
- **Story:** As a visitor of the public repository, I want it to present the Northstar assistant as Tim's product, not as a course template, so that I understand the project in a few minutes.
- **Source:** Tim (S3 plan review)
- **Depends on:** B-508, B-510
- **AC:**
  - [x] README rewritten as a project showcase (problem, user, screenshot, architecture, key results, release decision, then setup).
  - [x] Course material (files `01`–`05`, teacher requirements, course images) moved into `docs/course/`; `backlog.md`, `decision_log.md`, `AGENTS.md`, `CLAUDE.md` stay in the root (D-032); references updated.
  - [x] `deliverables/` file names unchanged; empty `Neuer Ordner/` removed; `.claude/` (slide skills), `*.zip` and `.DS_Store` git-ignored, kept locally only (D-032).
  - [x] All links checked; tests green.

---

## Optional Extensions (after all phases)

- **Teacher:** only after the required phases are complete — parked

### B-509: Optional extensions · Status: Optional
- **Priority:** Optional · **Session:** Parked
- **Story:** As the AI PM, I want 1–2 extensions that address an observed limitation so that improvements are evidence-driven.
- **Source:** 05 › Optional Extensions
- **Depends on:** B-508
- **AC:**
  - [ ] Extension chosen from an observed failure; baseline recorded; before/after evidence shown.
