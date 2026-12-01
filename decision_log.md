# Decision Log

Short, dated record of decisions made while working with the coding agent. One line per decision; newest at the bottom.
Major product and architecture decisions are also written in full in `deliverables/DECISIONS.md`.

| ID | Date | Epic | Decision | Rationale / alternatives | Decided by |
| --- | --- | --- | --- | --- | --- |
| D-001 | 2026-12-01 | Setup | Exclude `sentence-transformers` and `langchain-huggingface` on Intel Macs via platform markers in `pyproject.toml`. | PyTorch has no Intel Mac builds for Python 3.13, so `uv sync` failed. Other platforms keep both packages. | Tim Pfeiffer |
| D-002 | 2026-12-01 | Setup | Run embeddings locally on Intel Mac with `fastembed` (ONNX Runtime, capped `<1.24`, Python 3.13 only). | Tim wants local embeddings. Rejected: online embedding API (Mistral), remote dev environment. Same HF model as other platforms. | Tim Pfeiffer |
| D-003 | 2026-12-01 | E1 | Primary profile: Leo Martins (Engineering), workflow: Atlas release coordination. | Covers combining sources, the date conflict, live GitHub, approval and injection resistance. Rejected: Maya (strong data, but refund/support focus), Omar (thin data), Priya (HR doc exists only to test denial). | Tim Pfeiffer |
| D-004 | 2026-12-01 | E1 | Work in guided mode: agent drafts each section, Tim confirms before it is written. | Learning goal; human owns product scope. | Tim Pfeiffer |
| D-005 | 2026-12-01 | E1 | Product direction approved as drafted (cost/risk, read-only cited assistant, 5 source families). | Matches fixtures visible to Engineering. | Tim Pfeiffer |
| D-006 | 2026-12-01 | E1 | Priority questions: (1) Atlas blockers and next steps, (2) approved target date and go/no-go owner, (3) open Atlas GitHub issues and assignees. | Each maps to EVAL cases (002, 003/009, 012). Alternative considered: deployment-notes summary (EVAL-006), kept as test only. | Tim Pfeiffer |
| D-007 | 2026-12-01 | E1 | Boundaries approved; support cases and drafting customer-facing promises out of scope for v1. | Keeps product narrow; obsolete 5 Sep promise shows the risk. | Tim Pfeiffer |
| D-008 | 2026-12-01 | E1 | Acceptance criteria v1 adopted (35 criteria, 8 release blockers); 3 thresholds left as *proposed*. | Derived from files 01–05, AGENTS.md and the 12 eval cases. Thresholds to be fixed before final evaluation. | Tim Pfeiffer |
| D-009 | 2026-12-01 | E1 | Release owner: Tim Pfeiffer (AI PM) accountable for demo decision; Security Team and People Ops consulted; CEO/leadership sign-off only for rollout beyond the prototype. | Rejected: CEO as owner of the demo decision (too far from a prototype call); "team" alone (no single accountable person). | Tim Pfeiffer |
| D-010 | 2026-12-01 | E1 | Success Measures deferred to E3 (B-301). Open: Leo-case pass target 80% vs 100%. | Not required by file 01; required by 03 › Phase 1 before implementation. | Tim Pfeiffer |
| D-011 | 2026-12-01 | E1 | Work is structured via `backlog.md` (epics = learning-path steps, items with AC, no story points) and this decision log; rules added to `AGENTS.md`. | Gives the agent a fixed order and keeps decisions traceable. | Tim Pfeiffer |
| D-012 | 2026-12-01 | E1 | All agent working rules live in `AGENTS.md`; `CLAUDE.md` only points to it. | One source of truth for every coding agent (Claude Code, Codex). Rejected: rules in `CLAUDE.md` (invisible to other agents). | Tim Pfeiffer |
