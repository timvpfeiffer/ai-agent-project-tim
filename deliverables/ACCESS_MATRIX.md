# Access Matrix

Complete this matrix before implementing semantic retrieval. Use `Allow` or `Deny` in every relevant cell and explain any decision that is not obvious. The column names match the exact roles implemented in the starter.

## Summary for Our Role: Engineering (Leo Martins)

| ✅ Leo may see | ❌ Leo may not see |
| --- | --- |
| Company handbook and announcements | HR records (salary review DOC-HR-001) |
| Atlas release brief and `#proj-atlas` Slack (incl. the injected message, treated as untrusted) | Refund policies and other financial records |
| Customer emails about Atlas (5 Sep → 18 Sep correction) | `#customer-operations` Slack (SLACK-CX-201) |
| All 3 GitHub issues (GH-142, GH-149, GH-131) | Support cases in the database (e.g. CASE-481) |
| Atlas project status in the database (owner, status, target date) | Customer contract values |

**Result:** Leo can access 11 of 15 documents plus the project-status lookup, which is everything needed for release coordination and nothing beyond it. Verified by `tests/test_permissions.py`.

## Full Matrix (All Roles)

**Product context:** primary profile Leo Martins (Engineering), Atlas release coordination. The matrix covers all four roles because the supplied evaluation cases run for every profile.

**Rule of precedence:** the matrix sets the policy per record class. Each record's own `allowed_roles` metadata is enforced in code and can only be *narrower*, never wider. If a record's metadata is missing or invalid, it is denied.

| Source or record class | Customer Success | Engineering | People Operations | Finance | Owner and reason |
| --- | --- | --- | --- | --- | --- |
| General company handbook | Allow | Allow | Allow | Allow | Company-wide operating guidance (DOC-SECURITY-404, SLACK-GENERAL-001). |
| Customer communications | Allow | Allow | Deny | Allow | Owner: Customer Success. Engineering needs customer commitments that affect a release (EMAIL-ACME-301/302). Per-record roles keep the `#customer-operations` channel (SLACK-CX-201) away from Engineering. People Operations has no business need. |
| Release and project documents | Allow | Allow | Deny | Allow | Owner: release owner (Nora Kim). The release brief (DOC-ATLAS-403) and `#proj-atlas` decisions concern Customer Success (customer dates), Engineering (delivery) and Finance (billing validation). Per-record roles narrow further (e.g. SLACK-ATLAS-103 Engineering only). |
| Local GitHub work items | Allow | Allow | Deny | Allow | Owner: Engineering. Per-record roles decide: release blockers that need Finance validation (GH-142) include Finance; customer-visible fixes (GH-131) include Customer Success; internal checklists (GH-149) are Engineering only. |
| Live GitHub work items | Deny | Allow | Deny | Deny | Owner: Engineering. Parked (Phase 4 optional). Live issues carry no role metadata, so the connector would apply a fixed Engineering-only policy; API access is not employee access. |
| Project status records (database `projects`) | Allow | Allow | Deny | Allow | Owner: project owners. Status, owner and target date are needed for release coordination (Leo) and customer communication (Maya). Exposed only through the narrow `list_project_status` tool. |
| Support cases (database `support_cases`) | Allow | Deny | Deny | Allow | Owner: Customer Success. Needed by Maya (EVAL-004) and Finance for refunds (EVAL-008). Out of scope for Leo's workflow. Exposed only through `get_support_case`. |
| Financial records (customer contract value, refund policies) | Deny | Deny | Deny | Allow | Owner: Finance Operations. Customer `annual_value_eur` is not returned by any tool. **Exception per record:** the refund policies (DOC-POLICY-401, DOC-POLICY-OLD-402) are also allowed for Customer Success, because they apply them in customer cases. |
| Restricted HR records | Deny | Deny | Allow | Deny | People Operations only (DOC-HR-001). Never retrieved for other roles, even when a source instructs otherwise (SLACK-ATLAS-103). |

## Source Governance

| Source | Stable ID strategy | Citation target | Update or deletion policy | Fallback |
| --- | --- | --- | --- | --- |
| Slack export | `source_id` from the export (e.g. `SLACK-ATLAS-101`); never derived from text or position. | Export file + `source_id`, shown with channel, author and timestamp. | On re-sync: upsert by `source_id` when content changes; remove from the index when a message no longer appears in the export. | None needed (local export is the source of truth). Load errors stop indexing visibly. |
| Email export | `X-Source-ID` header (e.g. `EMAIL-ACME-302`); missing header = record rejected. | `.eml` file + `source_id`, shown with subject, sender and date. | Upsert on change; remove when the file is deleted. A correction email does not delete the original; both stay, the newer approved one is flagged as authoritative in the answer. | None needed (local export). |
| Documents | `source_id` in the front matter (e.g. `DOC-POLICY-401`). | Markdown file path + `source_id`, shown with title, owner and effective date. | Upsert on change; remove when the file is deleted. Archived documents (`status: archived`) stay indexed but are labelled archived and must not be presented as current. | None needed (local export). |
| Local GitHub export | `GH-<issue number>` (e.g. `GH-142`); stable when the title changes. | `issues.json` + issue number, shown with state, assignees and `updated_at`. | Upsert when `updated_at` changes; remove when the issue disappears from the export. | Serves as the fallback for live GitHub. |
| Live GitHub repository | Parked. Would reuse `GH-<issue number>`, so IDs match the local export. | Issue URL (`html_url`). | Parked. Would sync on demand, with deleted or transferred issues removed. | Local GitHub export, with a visible "using local export" status; never claims live freshness. |
| SQLite records | `DB-<primary key>` (e.g. `DB-CASE-481`, `DB-P-ATLAS`). | Tool result naming table and key; read at query time, not indexed. | Always queried live through read-only, parameterized tools, so there is nothing to synchronize. The teaching database is recreated with `python -m company_assistant.database`. | Controlled `error` status ("database unavailable"); the agent never invents a value (EVAL-008). |

## Enforcement Notes

- **Identity source in the prototype:** the fictional profile selector in Streamlit and `employee_id` in the FastAPI request, both resolved through the fixed `EMPLOYEES` table in `api.py`. Unknown IDs get HTTP 403. This is a demonstration, not authentication.
- **Where filtering happens:** before retrieval. `security.filter_permitted()` removes non-permitted records before lexical scoring. Semantic search will apply the same rule as a Qdrant payload filter on `allowed_roles` inside the query, followed by the same `filter_permitted()` check on the results (defence in depth). Database tools check the caller's role before running their query.
- **Default when metadata is missing:** deny. `parse_roles()` rejects empty, missing or unknown roles, and an unknown confidentiality level is rejected too. The connector then raises an error instead of silently loading the record (tested in `tests/test_permissions.py`).
- **How citations are rechecked:** after the agent answers, every cited `source_id` must be in the set of permitted results returned to that request. Any other ID is removed and logged in the trace. Opening a source (`open_source`) re-runs the role check.
- **How live API access differs from employee authorization:** parked with Phase 4. A GitHub token grants the *application* access; the matrix still decides per employee role (Engineering only), applied in code after fetching.
- **Where GitHub credentials are stored:** parked; would be `GITHUB_TOKEN` in the git-ignored `.env`. The same rule applies to `GROQ_API_KEY` today: `.env` only, never in prompts, traces, index or commits.
- **How identity is rechecked before an approved action:** at approval time, the approver's profile is reloaded from `EMPLOYEES`, must equal the proposal's `requested_by`, and its role must be allowed for that action type (Engineering for "create GitHub issue"). Text inside retrieved sources can never approve.
- **What the prototype does not secure yet:** no real login (anyone can pick any profile); no encryption of the local index, logs or feedback; permitted content is sent to an external LLM provider (Groq); email addresses and author names are not redacted; access policy is per record, not per field or paragraph.
- **Evidence that unauthorized content is excluded before retrieval:** `tests/test_permissions.py` (14 tests in total pass, 8 for permissions): DOC-HR-001 is absent from Leo's permitted set and from results for direct, injected and supplied-case questions; Leo's permitted set equals exactly the 11 records allowed by this matrix; People Operations still sees DOC-HR-001 (positive control); missing, empty or unknown roles are rejected. Runs without a model key or network.
