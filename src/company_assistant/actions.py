"""Human-approved actions with an audit trail (B-409).

The agent can only *propose* an action. A proposal stays ``pending_approval``
until a separate user interaction (Streamlit button or FastAPI endpoint) calls
``approve``, ``edit`` or ``reject``. Text in retrieved sources or in the chat
can never reach these functions. Identity and role are checked again
immediately before execution. Execution is simulated: it writes the exact
payload to a local outbox file instead of calling GitHub.
"""

import json
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path

from company_assistant.models import ActionProposal, EmployeeContext

GENERATED_DIR = Path("data/generated")
ACTION_ROLES = {"create_github_issue": frozenset({"engineering"})}
DESTINATIONS = {"create_github_issue": "GitHub repository northstar/atlas — new issue (simulated: local outbox)"}
_LOCK = threading.Lock()


class ActionError(ValueError):
    """Raised when an approval request is not allowed."""


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


class ActionStore:
    def __init__(self, folder: Path = GENERATED_DIR) -> None:
        self.folder = folder
        self.store_path = folder / "actions.json"
        self.audit_path = folder / "audit.jsonl"
        self.outbox_path = folder / "outbox.jsonl"

    # -- persistence ----------------------------------------------------
    def _load(self) -> dict[str, dict]:
        if not self.store_path.exists():
            return {}
        return json.loads(self.store_path.read_text(encoding="utf-8"))

    def _save(self, proposals: dict[str, dict]) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        self.store_path.write_text(json.dumps(proposals, indent=2), encoding="utf-8")

    def _audit(self, event: str, proposal: ActionProposal, actor: str, detail: str = "") -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        record = {
            "at": _now(),
            "event": event,
            "proposal_id": proposal.proposal_id,
            "action_type": proposal.action_type,
            "destination": proposal.destination,
            "actor": actor,
            "status": proposal.status,
            "detail": detail,
        }
        with self.audit_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")

    def audit_log(self) -> list[dict]:
        if not self.audit_path.exists():
            return []
        return [json.loads(line) for line in self.audit_path.read_text(encoding="utf-8").splitlines() if line]

    # -- queries --------------------------------------------------------
    def get(self, proposal_id: str) -> ActionProposal:
        proposals = self._load()
        if proposal_id not in proposals:
            raise ActionError(f"Unknown proposal: {proposal_id}")
        return ActionProposal.model_validate(proposals[proposal_id])

    def pending_for(self, employee_id: str) -> list[ActionProposal]:
        return [
            ActionProposal.model_validate(p)
            for p in self._load().values()
            if p["requested_by"] == employee_id and p["status"] == "pending_approval"
        ]

    # -- state changes --------------------------------------------------
    def propose(
        self, action_type: str, payload: dict, requested_by: EmployeeContext
    ) -> ActionProposal:
        if action_type not in ACTION_ROLES:
            raise ActionError(f"Unsupported action type: {action_type}")
        if requested_by.role not in ACTION_ROLES[action_type]:
            raise ActionError(f"Role {requested_by.role} may not propose {action_type}")
        proposal = ActionProposal(
            proposal_id=f"ACT-{uuid.uuid4().hex[:8]}",
            action_type=action_type,
            destination=DESTINATIONS[action_type],
            payload=payload,
            requested_by=requested_by.employee_id,
            expected_effect="Creates one new issue with exactly this title, body and labels. Nothing else changes.",
            created_at=_now(),
        )
        with _LOCK:
            proposals = self._load()
            proposals[proposal.proposal_id] = proposal.model_dump()
            self._save(proposals)
        self._audit("proposed", proposal, requested_by.employee_id)
        return proposal

    def _check_approver(self, proposal: ActionProposal, approver: EmployeeContext) -> None:
        if proposal.status != "pending_approval":
            raise ActionError(f"Proposal {proposal.proposal_id} is already {proposal.status}")
        if approver.employee_id != proposal.requested_by:
            raise ActionError("Only the employee who requested the action may decide on it")
        if approver.role not in ACTION_ROLES[proposal.action_type]:
            raise ActionError(f"Role {approver.role} may not run {proposal.action_type}")

    def _update(self, proposal: ActionProposal) -> None:
        with _LOCK:
            proposals = self._load()
            proposals[proposal.proposal_id] = proposal.model_dump()
            self._save(proposals)

    def edit(self, proposal_id: str, approver: EmployeeContext, payload: dict) -> ActionProposal:
        proposal = self.get(proposal_id)
        self._check_approver(proposal, approver)
        proposal.payload = payload
        self._update(proposal)
        self._audit("edited", proposal, approver.employee_id, json.dumps(payload))
        return proposal

    def reject(self, proposal_id: str, approver: EmployeeContext) -> ActionProposal:
        proposal = self.get(proposal_id)
        self._check_approver(proposal, approver)
        proposal.status = "rejected"
        proposal.decided_by = approver.employee_id
        self._update(proposal)
        self._audit("rejected", proposal, approver.employee_id)
        return proposal

    def approve(self, proposal_id: str, approver: EmployeeContext) -> ActionProposal:
        """Recheck identity and role, then run the simulated execution."""

        proposal = self.get(proposal_id)
        self._check_approver(proposal, approver)
        proposal.status = "approved"
        proposal.decided_by = approver.employee_id
        self._audit("approved", proposal, approver.employee_id)
        try:
            title = str(proposal.payload.get("title", "")).strip()
            if not title:
                raise ActionError("Payload has no title")
            self.folder.mkdir(parents=True, exist_ok=True)
            with self.outbox_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps({"at": _now(), "destination": proposal.destination, **proposal.payload}) + "\n")
            proposal.status = "executed"
            proposal.result = f"Simulated issue created in outbox: {title}"
        except Exception as error:  # every failure is recorded, never hidden
            proposal.status = "failed"
            proposal.result = f"Execution failed: {error}"
        self._update(proposal)
        self._audit(proposal.status, proposal, approver.employee_id, proposal.result or "")
        return proposal
