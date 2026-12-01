# Decision Log

Record meaningful product and architecture decisions, not every small edit.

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
