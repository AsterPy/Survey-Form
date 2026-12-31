class EmailDeliveryError(RuntimeError):
    """Raised when the external Email Service is unavailable."""


class EmailService:
    def __init__(self, fail: bool = False):
        self.fail = fail
        self.sent: list[dict] = []

    def send_confirmation(self, to_email: str, response_id: int, submitted_at: str) -> None:
        if self.fail:
            raise EmailDeliveryError("Email Service unavailable (simulated outage)")
        self.sent.append(
            {
                "to": to_email,
                "response_id": response_id,
                "submitted_at": submitted_at,
            }
        )
