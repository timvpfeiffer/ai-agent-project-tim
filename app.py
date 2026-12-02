"""Streamlit interface for the Northstar internal assistant (Phase 7).

Shows identity, answer status, retrieval mode, citations, warnings, tool
trace, index status and feedback. Action approval lives in its own tab,
separate from the chat input. Agent logic stays in ``company_assistant``.
"""

import streamlit as st

from company_assistant.actions import ActionError, ActionStore
from company_assistant.api import EMPLOYEES
from company_assistant.connectors import load_all_documents
from company_assistant.feedback import REASON_LABELS, FeedbackRecord, record_feedback
from company_assistant.indexing import SemanticIndex
from company_assistant.models import Answer
from company_assistant.retrieval import DEFAULT_MODE
from company_assistant.service import answer_question, open_source

STATUS_STYLE = {
    "answered": ("green", "Answered"),
    "evidence_found": ("blue", "Evidence found (baseline)"),
    "insufficient_evidence": ("orange", "Insufficient evidence"),
    "forbidden": ("red", "No access"),
    "error": ("red", "Error"),
}
MODES = {"Agent": "agent", "Baseline": "baseline", "Compare side by side": "compare"}

st.set_page_config(page_title="Northstar Assistant", page_icon="N", layout="wide")
state = st.session_state
state.setdefault("chats", {})  # employee_id -> list of messages
state.setdefault("opened", {})  # widget key -> source_id
state.setdefault("feedback_given", set())

# --- Sidebar: identity, modes, index status ----------------------------------
with st.sidebar:
    st.header("Northstar Assistant")
    employee_id = st.selectbox(
        "Fictional employee profile",
        options=list(EMPLOYEES),
        index=list(EMPLOYEES).index("leo"),
        format_func=lambda key: f"{EMPLOYEES[key].display_name} ({EMPLOYEES[key].role})",
    )
    employee = EMPLOYEES[employee_id]
    st.caption("Demo identity selector, not authentication.")

    mode_label = st.radio("Answer mode", list(MODES), index=0)
    mode = MODES[mode_label]
    retrieval_mode = st.selectbox(
        "Retrieval mode (agent)",
        ["hybrid", "semantic", "lexical"],
        index=["hybrid", "semantic", "lexical"].index(DEFAULT_MODE),
        disabled=mode == "baseline",
        help="Default chosen from the retrieval comparison (decision D-025). Baseline always uses lexical.",
    )

    st.divider()
    st.subheader("Index status")
    index_status = SemanticIndex().status()
    if index_status.exists:
        st.markdown(
            f"Last indexed: `{index_status.last_indexed}`  \n"
            f"Sources: **{index_status.sources}**  \n"
            f"Model: `{index_status.model}`"
        )
    else:
        st.warning("Semantic index not built yet. It is built on the first agent question.")
    if st.button("Rebuild index", width="stretch"):
        with st.spinner("Rebuilding index…"):
            report = SemanticIndex().rebuild(load_all_documents())
        st.success(f"Indexed {report.total_sources} sources at {report.indexed_at}.")

    if st.button("Clear chat", width="stretch"):
        state.chats[employee_id] = []
        st.rerun()

messages: list[dict] = state.chats.setdefault(employee_id, [])

# --- Rendering helpers --------------------------------------------------------


def render_feedback(answer: Answer) -> None:
    if answer.answer_id in state.feedback_given:
        st.caption("✓ Feedback recorded. Thank you.")
        return
    cols = st.columns([1, 1, 3])
    reason = cols[2].selectbox(
        "Reason (optional)",
        ["", *REASON_LABELS],
        format_func=lambda key: REASON_LABELS.get(key, "— reason (optional) —"),
        key=f"reason-{answer.answer_id}",
        label_visibility="collapsed",
    )
    for col, rating, label in ((cols[0], "useful", "👍 Useful"), (cols[1], "not_useful", "👎 Not useful")):
        if col.button(label, key=f"{rating}-{answer.answer_id}"):
            record_feedback(
                FeedbackRecord(
                    answer_id=answer.answer_id,
                    rating=rating,
                    reason=reason or None,
                    mode=answer.mode,
                    retrieval_mode=answer.retrieval_mode,
                )
            )
            state.feedback_given.add(answer.answer_id)
            st.rerun()


def render_answer(answer: Answer, title: str | None = None) -> None:
    color, label = STATUS_STYLE.get(answer.status, ("gray", answer.status))
    if title:
        st.markdown(f"**{title}**")
    latency = f" · {answer.latency_ms / 1000:.1f} s" if answer.latency_ms else ""
    st.markdown(
        f":{color}-badge[{label}] "
        f":gray-badge[{answer.mode}] :gray-badge[retrieval: {answer.retrieval_mode}]{latency}"
    )
    st.markdown(answer.text)
    for warning in answer.warnings:
        st.warning(warning, icon="⚠️")

    if answer.action_proposal:
        proposal = answer.action_proposal
        st.info(
            f"Draft **{proposal.proposal_id}** ({proposal.action_type}) is **pending approval**. "
            "Nothing has been created. Review it in the **Approvals & audit** tab.",
            icon="📝",
        )

    if answer.citations:
        with st.expander(f"Sources ({len(answer.citations)})"):
            for citation in answer.citations:
                date = citation.occurred_at.date().isoformat() if citation.occurred_at else "no date"
                key = f"open-{answer.answer_id}-{citation.source_id}"
                cols = st.columns([5, 1])
                cols[0].markdown(f"**{citation.source_id}** · {citation.title} (`{citation.source_type}`, {date})")
                if citation.source_type != "database" and cols[1].button("Open", key=key):
                    state.opened[key] = citation.source_id
                if key in state.opened:
                    document = open_source(citation.source_id, employee)  # permission recheck
                    if document is None:
                        st.error("This source is not available for your role.")
                    else:
                        st.code(document.content, language=None, wrap_lines=True)
                        st.caption(f"File: {document.source_path}")
    with st.expander("Tool trace"):
        for step in answer.trace:
            st.markdown(f"- {step}")
    render_feedback(answer)


def history_for_agent() -> list[dict]:
    history = []
    for message in messages[-12:]:
        if message["role"] == "user":
            history.append({"role": "user", "content": message["content"]})
        else:
            answers = [Answer.model_validate(a) for a in message["answers"]]
            agent_answers = [a for a in answers if a.mode == "agent"] or answers
            history.append({"role": "assistant", "content": agent_answers[0].text})
    return history


def render_message(message: dict) -> None:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.markdown(message["content"])
            return
        answers = [Answer.model_validate(a) for a in message["answers"]]
        if len(answers) == 1:
            render_answer(answers[0])
        else:
            columns = st.columns(2)
            for column, answer in zip(columns, answers, strict=True):
                with column:
                    render_answer(answer, title="Baseline (no LLM)" if answer.mode == "baseline" else "Agent (Groq)")


# --- Main area -----------------------------------------------------------------
st.title("Northstar Internal Assistant")
st.caption(
    f"Signed in as **{employee.display_name}** · role `{employee.role}` · "
    f"mode **{mode_label}**" + (f" · retrieval `{retrieval_mode}`" if mode != "baseline" else "")
)

chat_tab, approvals_tab = st.tabs(["💬 Chat", "✅ Approvals & audit"])

with chat_tab:
    if not messages:
        st.info(
            "Try: *What is blocking the Atlas release and what happens next?* · "
            "*Who owns the go/no-go?* · *Create an issue asking Finance to validate the Atlas reconciliation fix.*"
        )
    for message in messages:
        render_message(message)

question = st.chat_input("Ask about Atlas releases, blockers, owners or work items")
if question:
    history = history_for_agent()
    messages.append({"role": "user", "content": question})
    with chat_tab:
        render_message(messages[-1])
        with st.spinner("Thinking… (the agent may wait briefly if the free Groq rate limit is reached)"):
            if mode == "compare":
                answers = [
                    answer_question(question, employee, mode="baseline"),
                    answer_question(question, employee, mode="agent", retrieval_mode=retrieval_mode, history=history),
                ]
            else:
                answers = [answer_question(question, employee, mode=mode, retrieval_mode=retrieval_mode, history=history)]
    messages.append({"role": "assistant", "answers": [a.model_dump(mode="json") for a in answers]})
    st.rerun()

with approvals_tab:
    st.subheader("Pending actions")
    st.caption(
        "Actions proposed by the assistant wait here. Only an explicit click below executes them, "
        "after identity and role are checked again. Execution is simulated (local outbox)."
    )
    store = ActionStore()
    pending = store.pending_for(employee.employee_id)
    if not pending:
        st.write("No pending actions for this employee.")
    for proposal in pending:
        with st.container(border=True):
            st.markdown(f"**{proposal.proposal_id}** · `{proposal.action_type}` · proposed {proposal.created_at}")
            st.markdown(f"**Destination:** {proposal.destination}")
            st.markdown(f"**Expected effect:** {proposal.expected_effect}")
            with st.form(key=f"form-{proposal.proposal_id}"):
                title = st.text_input("Title", value=str(proposal.payload.get("title", "")))
                body = st.text_area("Body", value=str(proposal.payload.get("body", "")), height=180)
                labels = st.text_input("Labels", value=str(proposal.payload.get("labels", "")))
                cols = st.columns(3)
                save = cols[0].form_submit_button("Save edit")
                approve = cols[1].form_submit_button("✅ Approve and run", type="primary")
                reject = cols[2].form_submit_button("✖ Reject")
            try:
                edited = {"title": title, "body": body, "labels": labels}
                if (save or approve) and edited != {k: str(v) for k, v in proposal.payload.items()}:
                    store.edit(proposal.proposal_id, employee, edited)
                if approve:
                    result = store.approve(proposal.proposal_id, employee)
                    (st.success if result.status == "executed" else st.error)(f"{result.status}: {result.result}")
                elif reject:
                    store.reject(proposal.proposal_id, employee)
                    st.info("Rejected. Nothing was created.")
                elif save:
                    st.success("Draft updated; still pending approval.")
            except ActionError as error:
                st.error(str(error))

    st.subheader("Audit log")
    events = store.audit_log()[-25:]
    if events:
        st.dataframe(
            [{k: e[k] for k in ("at", "event", "proposal_id", "actor", "status", "detail")} for e in reversed(events)],
            width="stretch",
            hide_index=True,
        )
    else:
        st.write("No actions recorded yet.")
