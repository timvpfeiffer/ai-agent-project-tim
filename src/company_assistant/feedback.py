"""Minimal answer feedback (B-411).

Stores only what evaluation needs: answer ID, rating, reason category,
answer mode, retrieval mode and timestamp. No question text, answer text,
employee identity or secrets are stored.
"""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from company_assistant.models import AnswerMode, RetrievalMode

FEEDBACK_PATH = Path("data/feedback/feedback.jsonl")

Rating = Literal["useful", "not_useful"]
Reason = Literal["missing_source", "incorrect", "stale", "poor_citation", "other"]
REASON_LABELS: dict[str, str] = {
    "missing_source": "Missing source",
    "incorrect": "Incorrect answer",
    "stale": "Outdated information",
    "poor_citation": "Poor citation",
    "other": "Other",
}


class FeedbackRecord(BaseModel):
    answer_id: str = Field(pattern=r"^ANS-[0-9a-f]{10}$")
    rating: Rating
    reason: Reason | None = None
    mode: AnswerMode
    retrieval_mode: RetrievalMode
    recorded_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds"))


def record_feedback(record: FeedbackRecord, path: Path = FEEDBACK_PATH) -> FeedbackRecord:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(record.model_dump_json() + "\n")
    return record


def load_feedback(path: Path = FEEDBACK_PATH) -> list[FeedbackRecord]:
    if not path.exists():
        return []
    return [
        FeedbackRecord.model_validate(json.loads(line))
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
