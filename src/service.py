"""Business logic for UC2 Submit Survey Response (and lifecycle transitions)."""

from datetime import datetime, timezone
import logging
import sqlite3

from src.email_service import EmailDeliveryError, EmailService
from src.state_machine import TransitionError, transition

logger = logging.getLogger(__name__)


class NotFoundError(Exception):
    pass


class SurveyService:
    def __init__(self, conn: sqlite3.Connection, email_service: EmailService):
        self.conn = conn
        self.email_service = email_service

    def get_response(self, response_id: int) -> dict:
        row = self.conn.execute(
            "SELECT id, survey_id, respondent_email, status, submitted_at FROM responses WHERE id = ?",
            (response_id,),
        ).fetchone()
        if row is None:
            raise NotFoundError(f"Response {response_id} not found")
        answers = self.conn.execute(
            "SELECT question_id, value FROM answers WHERE response_id = ? ORDER BY question_id",
            (response_id,),
        ).fetchall()
        return {
            "id": row["id"],
            "survey_id": row["survey_id"],
            "respondent_email": row["respondent_email"],
            "status": row["status"],
            "submitted_at": row["submitted_at"],
            "answers": {a["question_id"]: a["value"] for a in answers},
        }

    def submit_response(self, response_id: int, answers: dict[int, str] | None = None) -> dict:
        """UC2 Submit Survey Response (Lab 1 spec, Lab 3 sequence diagram, Lab 4 ADR-001)."""
        resp = self.conn.execute(
            "SELECT id, survey_id, respondent_email, status FROM responses WHERE id = ?",
            (response_id,),
        ).fetchone()
        if resp is None:
            raise NotFoundError(f"Response {response_id} not found")

        survey = self.conn.execute(
            "SELECT id, status FROM surveys WHERE id = ?",
            (resp["survey_id"],),
        ).fetchone()

        required_rows = self.conn.execute(
            "SELECT id FROM questions WHERE survey_id = ? AND is_required = 1",
            (resp["survey_id"],),
        ).fetchall()
        required_ids = [r["id"] for r in required_rows]

        # Combine stored answers with any updated answers sent in the submit payload
        stored = {
            r["question_id"]: r["value"]
            for r in self.conn.execute(
                "SELECT question_id, value FROM answers WHERE response_id = ?",
                (response_id,),
            ).fetchall()
        }
        merged = dict(stored)
        if answers:
            for q_id, val in answers.items():
                merged[int(q_id)] = str(val)

        missing = [q_id for q_id in required_ids if not merged.get(q_id, "").strip()]

        try:
            new_status = transition(
                resp["status"],
                "submit",
                survey_open=(survey["status"] == "Open"),
                all_required_answered=(len(missing) == 0),
            )
        except TransitionError as err:
            if err.status_code == 422:
                err.details = {"missing_question_ids": missing}
            raise

        # Persist answers + Submitted status BEFORE calling Email Service (ADR-001)
        submitted_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if answers:
            for q_id, val in answers.items():
                self.conn.execute(
                    """
                    INSERT INTO answers (response_id, question_id, value)
                    VALUES (?, ?, ?)
                    ON CONFLICT(response_id, question_id) DO UPDATE SET value = excluded.value
                    """,
                    (response_id, int(q_id), str(val)),
                )
        self.conn.execute(
            "UPDATE responses SET status = ?, submitted_at = ? WHERE id = ?",
            (new_status, submitted_at, response_id),
        )
        self.conn.commit()

        # Call external Email Service without rolling back on failure (UC2 ext 5a / ADR-001)
        email_sent = True
        warning = None
        try:
            self.email_service.send_confirmation(
                resp["respondent_email"], response_id, submitted_at
            )
        except EmailDeliveryError as exc:
            logger.warning("Email delivery failed for response %s: %s", response_id, exc)
            email_sent = False
            warning = "Response submitted, but confirmation email could not be sent."

        result = {
            "id": response_id,
            "status": new_status,
            "submitted_at": submitted_at,
            "email_sent": email_sent,
        }
        if warning:
            result["warning"] = warning
        return result

    def _apply_event(self, response_id: int, event: str) -> dict:
        resp = self.conn.execute(
            "SELECT id, survey_id, status FROM responses WHERE id = ?",
            (response_id,),
        ).fetchone()
        if resp is None:
            raise NotFoundError(f"Response {response_id} not found")
        survey = self.conn.execute(
            "SELECT status FROM surveys WHERE id = ?",
            (resp["survey_id"],),
        ).fetchone()
        new_status = transition(
            resp["status"],
            event,
            survey_open=(survey["status"] == "Open"),
        )
        self.conn.execute(
            "UPDATE responses SET status = ? WHERE id = ?",
            (new_status, response_id),
        )
        self.conn.commit()
        return {"id": response_id, "status": new_status}

    def review_response(self, response_id: int) -> dict:
        return self._apply_event(response_id, "review")

    def withdraw_response(self, response_id: int) -> dict:
        return self._apply_event(response_id, "withdraw")
