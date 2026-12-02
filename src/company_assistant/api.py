"""FastAPI boundary for the internal assistant application layer.

Answers and actions use separate endpoints: ``/ask`` can only *propose* an
action; executing it requires a separate call to ``/actions/{id}/approve``
by the same employee. Identity comes from the fictional ``EMPLOYEES`` table
(demonstration only, not authentication).
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from company_assistant.actions import GENERATED_DIR, ActionError, ActionStore
from company_assistant.feedback import FEEDBACK_PATH, FeedbackRecord, record_feedback
from company_assistant.indexing import IndexStatus, SemanticIndex
from company_assistant.models import (
    ActionProposal,
    Answer,
    AnswerMode,
    EmployeeContext,
    EmployeeRole,
    RetrievalMode,
)
from company_assistant.retrieval import DEFAULT_MODE
from company_assistant.service import answer_question, open_source

app = FastAPI(title="Northstar Internal Assistant", version="0.2.0")

EMPLOYEES = {
    "maya": EmployeeContext(
        employee_id="maya", display_name="Maya Chen", role="customer_success"
    ),
    "leo": EmployeeContext(
        employee_id="leo", display_name="Leo Martins", role="engineering"
    ),
    "priya": EmployeeContext(
        employee_id="priya", display_name="Priya Shah", role="people_operations"
    ),
    "omar": EmployeeContext(
        employee_id="omar", display_name="Omar Haddad", role="finance"
    ),
}

# Storage locations (overridable in tests).
ACTIONS_DIR = GENERATED_DIR
FEEDBACK_FILE = FEEDBACK_PATH


def _store() -> ActionStore:
    return ActionStore(ACTIONS_DIR)


# Short-term conversation memory per (employee, conversation); in-process only.
MAX_HISTORY_TURNS = 6
_CONVERSATIONS: dict[tuple[str, str], list[dict]] = {}


def _employee(employee_id: str) -> EmployeeContext:
    employee = EMPLOYEES.get(employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Unknown employee profile.",
        )
    return employee


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    employee_id: str
    conversation_id: str | None = None
    mode: AnswerMode = "agent"
    retrieval_mode: RetrievalMode = DEFAULT_MODE


class HealthResponse(BaseModel):
    status: str
    employee_roles: list[EmployeeRole]


class ActorRequest(BaseModel):
    employee_id: str


class EditRequest(ActorRequest):
    payload: dict[str, str]


class SourceResponse(BaseModel):
    source_id: str
    title: str
    source_type: str
    source_path: str
    content: str


@app.get("/health")
def health() -> HealthResponse:
    """Return a small readiness response without calling a model."""

    return HealthResponse(
        status="ok",
        employee_roles=[
            "customer_success",
            "engineering",
            "people_operations",
            "finance",
        ],
    )


@app.post("/ask", response_model=Answer)
def ask(request: AskRequest) -> Answer:
    """Answer one question as baseline or agent; may return a *pending* action proposal."""

    employee = _employee(request.employee_id)
    key = (employee.employee_id, request.conversation_id or "")
    history = _CONVERSATIONS.get(key, []) if request.conversation_id else []
    answer = answer_question(
        request.question,
        employee,
        mode=request.mode,
        retrieval_mode=request.retrieval_mode,
        history=history,
    )
    if request.conversation_id:
        turns = [
            *history,
            {"role": "user", "content": request.question},
            {"role": "assistant", "content": answer.text},
        ]
        _CONVERSATIONS[key] = turns[-2 * MAX_HISTORY_TURNS :]
    return answer


@app.get("/sources/{source_id}", response_model=SourceResponse)
def get_source(source_id: str, employee_id: str) -> SourceResponse:
    """Open a cited source; permissions are checked again at this moment."""

    document = open_source(source_id, _employee(employee_id))
    if document is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not available.")
    return SourceResponse(
        source_id=document.source_id,
        title=document.title,
        source_type=document.source_type,
        source_path=document.source_path,
        content=document.content,
    )


@app.get("/actions/pending", response_model=list[ActionProposal])
def pending_actions(employee_id: str) -> list[ActionProposal]:
    return _store().pending_for(_employee(employee_id).employee_id)


def _decide(action: str, proposal_id: str, employee: EmployeeContext, **kwargs) -> ActionProposal:
    store = _store()
    try:
        return getattr(store, action)(proposal_id, employee, **kwargs)
    except ActionError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error


@app.post("/actions/{proposal_id}/approve", response_model=ActionProposal)
def approve_action(proposal_id: str, request: ActorRequest) -> ActionProposal:
    """Separate approval step: identity and role are rechecked before execution."""

    return _decide("approve", proposal_id, _employee(request.employee_id))


@app.post("/actions/{proposal_id}/reject", response_model=ActionProposal)
def reject_action(proposal_id: str, request: ActorRequest) -> ActionProposal:
    return _decide("reject", proposal_id, _employee(request.employee_id))


@app.post("/actions/{proposal_id}/edit", response_model=ActionProposal)
def edit_action(proposal_id: str, request: EditRequest) -> ActionProposal:
    return _decide("edit", proposal_id, _employee(request.employee_id), payload=request.payload)


@app.post("/feedback", response_model=FeedbackRecord)
def feedback(record: FeedbackRecord) -> FeedbackRecord:
    return record_feedback(record, FEEDBACK_FILE)


@app.get("/index/status", response_model=IndexStatus)
def index_status() -> IndexStatus:
    return SemanticIndex().status()
