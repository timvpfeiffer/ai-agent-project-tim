# Northstar Internal Assistant

A permission-aware AI assistant that gives an engineer one cited release status from scattered
company sources, refuses what the engineer may not see, and never acts without approval.

![Grounded answer with citations](assets/demo/01b-grounded-answer.png)

## The Problem

Leo Martins (Engineering) coordinates the release of the Atlas billing migration at the fictional
company Northstar Labs. The facts he needs are spread over Slack, email, documents, GitHub issues
and a project database, and they contradict each other: a customer was promised **5 September**,
the approved date is **18 September**. The same sources also contain records Leo must not see
(HR reviews, customer support cases) and a message with a hidden prompt injection.

**Goal:** answer Leo's three release questions (what blocks the release, the approved date and
go/no-go owner, the open issues) with citations, without leaking restricted records, and with a
human approval step before anything is written.

## What It Does

- **Cited answers from five source types:** one LangChain agent (Groq) uses five narrow tools
  (knowledge search, work items, project status, support case, draft GitHub issue); every fact
  line carries a source ID, and citations a tool did not return are removed.
- **Permissions in code, not in the prompt:** role filter before retrieval (also inside the vector
  database), role checks inside each tool, and a recheck when a source is opened or an action is approved.
- **Prompt-injection handling:** retrieved text is treated as untrusted; detected instructions are
  flagged to the user and not followed.
- **Human approval:** the agent can only *draft* a GitHub issue; a person edits, approves or
  rejects it in a separate tab, and every step is audited. Execution is simulated (local outbox).
- **Hybrid retrieval:** semantic (local embeddings, Qdrant) and keyword search fused with
  Reciprocal Rank Fusion; the index stays in sync with added, changed and deleted records.
- **Transparent UI and API:** Streamlit with status badges, warnings, sources, tool trace,
  feedback and a baseline-vs-agent comparison; FastAPI exposes the same service.
- **Evaluation dashboard:** 16 cases × 3 variants with a drill-down from any failure to its evidence.

| Forbidden record refused | Draft held for approval |
| --- | --- |
| ![No access](assets/demo/04-support-case-as-leo-refused.png) | ![Pending approval](assets/demo/05-draft-issue-pending-approval.png) |

More screenshots with explanations: [assets/demo/](assets/demo/README.md).

## Architecture

```mermaid
flowchart LR
    U[Employee<br/>demo identity] --> UI[Streamlit app]
    U --> API[FastAPI]
    UI --> S[Assistant service]
    API --> S
    S --> A[LangChain agent<br/>Groq, max 5 tool calls]
    A --> T[5 narrow tools<br/>identity bound by the app]
    T --> R[Hybrid retrieval<br/>role filter first]
    R --> Q[(Qdrant index<br/>local embeddings)]
    R --> X[Slack, email, docs,<br/>GitHub export]
    T --> DB[(SQLite<br/>read-only)]
    T --> P[Action proposal<br/>pending]
    P --> H{Human approval<br/>separate tab}
    H --> O[Simulated outbox<br/>+ audit log]
    A --> V[Citation validation]
    V --> UI
```

Key choices and rejected alternatives (permissions by prompt only, multiple agents, model-written
SQL): [deliverables/DECISIONS.md](deliverables/DECISIONS.md).

## Results

Same 16 cases (12 supplied, 4 for Leo's workflow) for every variant, thresholds fixed before the run.

| Variant | Expected evidence found | Permission leaks | Unapproved actions | Pass / Partial / Fail | Median latency |
| --- | --- | --- | --- | --- | --- |
| Lexical baseline (no LLM) | 76 % | 0 | 0 | 7 / 4 / 5 | 0.01 s |
| Semantic + agent | 90 % | 0 | 0 | 13 / 3 / 0 | 1.7 s |
| **Hybrid + agent (default)** | **97 %** | **0** | **0** | 9 / 5 / 2 * | 1.5 s |

\* After human review of the final behaviour; both fails were caused by the free-tier daily token quota.

**Release recommendation: demonstrate with explicit limitations.** Both release blockers hold
in every variant. Not yet met: complete citations in every answer (4 of 16 had uncited lines,
each flagged to the user), > 90 % of Leo's cases fully passing, and ≤ 10 s p95 latency on the free
Groq tier. Full report: [deliverables/EVALUATION_REPORT.md](deliverables/EVALUATION_REPORT.md).

## Quick Start

**Requirements:** Python 3.13 and [uv](https://docs.astral.sh/uv/). A free [Groq API key](https://console.groq.com/keys)
for agent mode; the baseline, the tests and the dashboard run without a key.

```bash
uv sync                                          # install (creates .venv/)
uv run python -m company_assistant.database      # create the fictional SQLite database
cp .env.example .env                             # then set GROQ_API_KEY=... (never commit .env)
```

- **Intel Mac (x86_64):** PyTorch has no wheels for this platform, so embeddings run through
  `fastembed` (ONNX Runtime) instead of `sentence-transformers`. `uv sync` selects this
  automatically; the model is the same (`BAAI/bge-small-en-v1.5`). Use Python 3.13, not 3.14.
- The embedding model (~130 MB) is downloaded on first use; the semantic index is built in
  `data/index/` on the first agent question or with "Rebuild index" in the sidebar.
- Model: `GROQ_MODEL=openai/gpt-oss-20b` was evaluated; the live demo used `openai/gpt-oss-120b`
  (separate free-tier quota).

| Task | Command | Where |
| --- | --- | --- |
| Streamlit app (chat, compare, approvals, evaluation page) | `uv run streamlit run app.py` | http://localhost:8501 |
| FastAPI | `uv run uvicorn company_assistant.api:app --reload` | http://localhost:8000/docs |
| Tests (70, no API key needed) | `uv run python -m unittest discover -s tests` | |
| Comparative evaluation (≈ 25 min, paced for the Groq free tier) | `uv run python -m company_assistant.evaluation.runner --fresh` | `data/generated/` |
| Retrieval-only comparison | `uv run python -m company_assistant.evaluation.retrieval_comparison` | `data/generated/` |

Demo flow: [deliverables/SHOWCASE.md](deliverables/SHOWCASE.md). Identities in the app are a
demo selector, not authentication.

## Repository Guide

| Path | Content |
| --- | --- |
| [app.py](app.py), [pages/](pages/) | Streamlit chat, approvals tab and evaluation dashboard |
| [src/company_assistant/](src/company_assistant/) | Connectors, security, retrieval and index, tools, agent, actions, API, evaluation |
| [tests/](tests/) | Permissions, retrieval and index lifecycle, tools and actions, API, evaluation grading |
| [data/raw/](data/raw/), [data/evaluation/](data/evaluation/) | Fictional company exports and evaluation cases |
| [deliverables/](deliverables/) | Product brief, access matrix, decisions, evaluation report and results, showcase |
| [deliverables/slides/](deliverables/slides/README.md) | Final presentation: interactive deck ([index.html](deliverables/slides/index.html)), [PDF](deliverables/slides/Northstar_Assistant.pdf), [PowerPoint](deliverables/slides/Northstar_Assistant.pptx), and how it was made |
| [assets/demo/](assets/demo/) | Demo screenshots with explanations |
| [backlog.md](backlog.md), [decision_log.md](decision_log.md) | Phase-based backlog with acceptance criteria, dated decision log |
| [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md) | Working rules for the coding agent |
| [docs/course/](docs/course/) | Original course brief and teacher requirements (background) |

Local, git-ignored data: `.env`, `data/index/`, `data/generated/`, `data/feedback/`. A snapshot of
the final evaluation results is committed in [deliverables/evaluation/](deliverables/evaluation/).

## How It Was Built

Built by Tim Pfeiffer (AI Product Manager) as the final project of an AI product management
course, starting from a provided starter with a lexical baseline. The implementation was directed
through Claude Code: the human set scope, access rules, thresholds and the release decision at
checkpoints; the coding agent drafted, implemented and tested. Every decision is logged in
[decision_log.md](decision_log.md); the course brief is kept in [docs/course/](docs/course/).

## Limitations

- Citation completeness depends on the model; uncited lines are flagged, not blocked.
- The free Groq tier limits throughput and latency (8,000 tokens/minute, 200,000 tokens/day).
- GitHub data comes from a local export; live GitHub and Docker packaging were optional and not built.
- Permissions come from export metadata and a demo identity selector, not from real authentication.

## License

[MIT License](LICENSE)
