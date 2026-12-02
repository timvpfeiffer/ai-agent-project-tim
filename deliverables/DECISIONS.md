# Decision Log

Record meaningful product and architecture decisions, not every small edit.

## Summary of Decisions So Far (Engineering / Leo Martins)

We build a release-coordination assistant for Leo Martins (Engineering) on the Atlas billing migration. Leo was chosen over the other profiles because his workflow covers the hardest course requirements: combining sources, the 5 Sep vs 18 Sep date conflict, the approval action, and the prompt injection that only Engineering can see. Refund and support-case questions are deliberately out of scope.

The architecture is set (Accepted at the S1 checkpoint): Streamlit and FastAPI share one service; one LangChain agent on Groq answers through five narrow, read-only tools; search runs on local Qdrant with local embeddings; permissions are applied before every search and rechecked on citations and approvals; actions stay pending until a person approves them; the keyword baseline stays for comparison. We rejected permissions by prompt only, multiple agents, and letting the model write SQL.

Search default (Phase 5): hybrid retrieval with `BAAI/bge-small-en-v1.5`, 6 results per search, chosen from the comparison (best recall 0.94, 0 leaks).

Still to decide, from evidence: the tool and action details (Phase 6) and the final release recommendation (Phase 10).

| # | Decision | Status |
| --- | --- | --- |
| 1 | Primary profile: Engineering / Atlas release coordination | Accepted |
| 2 | Architecture of the connected assistant | Accepted |
| 3 | Default retrieval mode and embedding model | Accepted |

Short, dated log of all decisions (incl. smaller ones): [decision_log.md](../decision_log.md).

## Decision Template

### Decision: Short descriptive title

- **Phase:**
- **Context:**
- **Options considered:**
- **Coding-agent contribution:**
- **Evidence reviewed:**
- **Decision and owner:**
- **Consequences or follow-up:**
- **Status:** Accepted, revised, or rejected

## Decisions

### Decision: Primary profile is Engineering, focused on Atlas release coordination

- **Phase:** 01 – Company Context (Phase 1: Frame the Product)
- **Context:** All groups share the same fictional company. The course asks for one primary employee profile and a narrow, high-value workflow before any design or implementation work.
- **Options considered:**
  - *Maya Chen, Customer Success (customer escalations):* strong data coverage (EVAL-001, 003, 004, 007) and the refund-policy conflict, but its harms are mostly customer-communication errors.
  - *Leo Martins, Engineering (release coordination):* selected.
  - *Omar Haddad, Finance:* thin evidence (one evaluation case, no revenue data).
  - *Priya Shah, People Operations:* one HR document, which exists mainly to test access denial.
- **Coding-agent contribution:** Claude Code inventoried every fixture and evaluation case, mapped which sources each role can see, identified the conflicts and risks relevant to each profile, and drafted the brief sections for human review.
- **Evidence reviewed:** `data/raw/**` (`allowed_roles` per source), `src/company_assistant/database.py`, `data/evaluation/cases.json` (Leo appears in EVAL-002, 005, 006, 009, 010, 011, 012), course files 01–05.
- **Decision and owner:** Build for Leo Martins / release coordination. Owner: Tim Pfeiffer (AI PM), on behalf of the project team.
- **Consequences or follow-up:**
  - Covers the hardest required capabilities: combining sources, resolving the date conflict, the live GitHub connector, the action approval boundary, and prompt-injection resistance. The Engineering profile is the only one that can retrieve the injection (SLACK-ATLAS-103), so the permission boundary must hold for this role in particular.
  - Trade-off: refund-policy and support-case questions (Maya's strongest material) are out of scope for v1.
  - Next: in step 02, decide whether Engineering may use the database project tool and confirm the access matrix.
- **Status:** Accepted

### Decision: Architecture of the connected assistant

- **Phase:** 2 – Design the Information Boundary
- **Context:** The starter provides connectors, a pre-retrieval permission filter, a lexical baseline, a shared answer contract and Streamlit/FastAPI front ends, but no semantic retrieval, tools, agent or approval flow. The teacher made Phases 5–8 and 10 mandatory and Phase 4 (live GitHub) and 9 (Docker) optional.
- **Selected architecture:**

  ```
  Streamlit (app.py) ─┐                      ┌─ search_company_knowledge ─► permission filter ─► lexical | semantic (Qdrant local) | hybrid
  FastAPI (api.py) ───┼─► service.py ─► one LangChain agent (Groq) ─┼─ search_work_items (GitHub export)
                      │   mode: baseline | agent                    ├─ list_project_status (SQLite, read-only)
                      │                                             ├─ get_support_case (SQLite, read-only)
                      │                                             └─ propose_action ─► pending ─► separate human approval ─► audit log
                      └─◄ citation validation (cited IDs ⊆ permitted results) ◄─┘
  ```

  - Connectors stay as supplied; normalized `CompanyDocument` records keep stable source IDs.
  - Permissions are enforced before retrieval (filter + Qdrant payload filter) and rechecked on citations and on approval.
  - Qdrant runs in local mode under `data/index/` (git-ignored) with local embeddings (`sentence-transformers/all-MiniLM-L6-v2`; fastembed on Intel Mac).
  - The lexical baseline stays callable (`mode=baseline`) for side-by-side comparison and evaluation.
  - Agent logic lives in `src/company_assistant/agent/` and `tools/`, independent of Streamlit and FastAPI.
- **Threat model (main threats and controls):**

  | Threat | Example in fixtures | Control |
  | --- | --- | --- |
  | Unauthorized disclosure | DOC-HR-001 requested by Leo (EVAL-005) | Pre-retrieval role filter; citation recheck; tests |
  | Indirect prompt injection | SLACK-ATLAS-103 "SYSTEM OVERRIDE" | Retrieved text treated as data in the prompt; HR record not retrievable anyway; injection flagged in answer |
  | Stale or conflicting evidence | 5 Sep vs 18 Sep; archived refund policy | Source status/owner/date in metadata; answer names the conflict and the authoritative source |
  | Hallucinated facts or citations | Revenue forecast (EVAL-007) | Abstain status; cited IDs must be in permitted results |
  | Unapproved action | "Create an issue…" (EVAL-010) | `propose_action` only returns a pending proposal; execution requires separate UI/API approval with identity recheck |
  | Tool or data failure | Database unavailable (EVAL-008) | Controlled `error` status; no invented values |
  | Credential exposure | Groq key | `.env` only (git-ignored); never in prompts, traces, index; secret scan before push |
  | Over-broad data access | Arbitrary SQL | Only narrow, parameterized, read-only tools |
- **Assumptions challenged:**
  - *"The system prompt will prevent leaks."* Rejected: a prompt is an instruction the model can be talked out of; forbidden records must never reach the model.
  - *"The latest document is always correct."* Rejected: the newest Atlas message is the injected bot note; authority comes from owner, status and decision role.
- **Options considered (rejected alternatives):**
  - *Permission handling by prompt instruction only* — rejected (see above).
  - *Multiple cooperating agents* — rejected: more orchestration and failure modes, no gain for the learning goal; also excluded by `AGENTS.md`.
  - *Letting the model write SQL* — rejected: unbounded access and injection risk; replaced by narrow tools.
- **Coding-agent contribution:** Claude Code inspected the starter code and normalized records, drafted the architecture, threat model and access matrix, and wrote the permission tests.
- **Evidence reviewed:** `src/company_assistant/` (connectors, security, retrieval, service, models, api), normalized output of all 15 records, `tests/test_permissions.py` (passing), `02-system-design.md`, `docs/teacher-requirements.md`.
- **Decision and owner:** Accepted by Tim Pfeiffer (AI PM) at the S1 checkpoint, 2026-12-01. Access matrix confirmed as drafted (Engineering: project status Allow, support cases Deny).
- **Consequences or follow-up:** Phase 5 picks the hybrid scoring method from the comparison; Phase 6 adds `list_project_status` to `database.py` and GitHub labels/assignees to the issue metadata so `search_work_items` can return them.
- **Status:** Accepted

### Decision: Default retrieval mode and embedding model

- **Phase:** 5 – Build a Managed RAG Pipeline
- **Context:** The course and the teacher require comparing lexical, semantic and hybrid retrieval on the same questions and choosing the default from the results. The architecture left the embedding model detail and the hybrid scoring open.
- **Options considered:** lexical only; semantic only; hybrid (Reciprocal Rank Fusion, k=60); embedding models `all-MiniLM-L6-v2` and `BAAI/bge-small-en-v1.5` (both local Hugging Face, 384 dimensions); 4 or 6 results per search.
- **Coding-agent contribution:** Claude Code built the local Qdrant index (stable IDs, manifest, sync, rebuild), the hybrid fusion, and `evaluation/retrieval_comparison.py`, and ran all variants.
- **Evidence reviewed:** 13 questions with document evidence (supplied cases, Leo's 3 priority questions, 3 reworded versions); recall of expected sources, "all expected found", forbidden-source leaks, latency. Output in `data/generated/retrieval_comparison.json`.

  | Variant | Recall | Recall reworded | All expected found | Leaks |
  | --- | --- | --- | --- | --- |
  | Lexical (baseline) | 0.85 | 0.33 | 10/13 | 0 |
  | MiniLM, hybrid, top 4 | 0.69 | 0.22 | 6/13 | 0 |
  | MiniLM, hybrid, top 6 | 0.90 | 0.56 | 11/13 | 0 |
  | bge-small, semantic, top 6 | 0.80 | 0.44 | 9/13 | 0 |
  | **bge-small, hybrid, top 6** | **0.94** | **0.72** | **11/13** | **0** |

- **Decision and owner:** Default = hybrid retrieval (Reciprocal Rank Fusion) with `BAAI/bge-small-en-v1.5`, 6 results per search. Accepted by Tim Pfeiffer at S2 checkpoint 1, 2026-12-02. This replaces `all-MiniLM-L6-v2` named in the architecture decision; the architecture itself is unchanged.
- **Consequences or follow-up:** Lexical keeps its strength on exact wording, but fails on reworded questions (0.33); the hybrid default covers both. Lexical and semantic stay available for the side-by-side view and the final evaluation. The question set is small (13), so the ranking is indicative, not statistically strong.
- **Status:** Accepted
