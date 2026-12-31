from enum import StrEnum


class ResponseStatus(StrEnum):
    DRAFT = "Draft"
    SUBMITTED = "Submitted"
    REVIEWED = "Reviewed"
    WITHDRAWN = "Withdrawn"


class TransitionError(Exception):
    def __init__(self, status_code: int, message: str, details: dict | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.details = details or {}


def transition(
    current: str,
    event: str,
    *,
    survey_open: bool = False,
    all_required_answered: bool = False,
) -> str:
    if current == "Draft" and event == "submit":
        if not survey_open:
            raise TransitionError(409, "Survey is not Open (BR-1)")
        if not all_required_answered:
            raise TransitionError(422, "Required questions are unanswered (BR-2)")
        return "Submitted"
    if current == "Draft" and event == "withdraw":
        return "Withdrawn"
    if current == "Submitted" and event == "review":
        return "Reviewed"
    if current == "Submitted" and event == "withdraw":
        if not survey_open:
            raise TransitionError(409, "Cannot withdraw after survey closes (BR-4)")
        return "Withdrawn"
    raise TransitionError(409, f"Event '{event}' is rejected in state '{current}' (BR-5)")
