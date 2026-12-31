import json
import os
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from src.app import create_server
from src.db import connect, init_db, seed_sample_data
from src.email_service import EmailService
from src.service import SurveyService
from src.state_machine import TransitionError


class TestUC2SubmitSurveyResponse(unittest.TestCase):
    def setUp(self):
        self.conn = connect(":memory:")
        init_db(self.conn)
        seed_sample_data(self.conn)
        self.email = EmailService(fail=False)
        self.service = SurveyService(self.conn, self.email)

    def tearDown(self):
        self.conn.close()

    def test_tc1_main_success_path(self):
        """TC1: Draft -> Submitted when survey is Open and required questions answered."""
        result = self.service.submit_response(1)
        self.assertEqual(result["status"], "Submitted")
        self.assertIsNotNone(result["submitted_at"])
        self.assertTrue(result["email_sent"])
        self.assertEqual(len(self.email.sent), 1)
        self.assertEqual(self.email.sent[0]["to"], "alice@example.com")

    def test_tc2_missing_required_question_rejected(self):
        """TC2 (BR-2 / UC2 ext 3a): Unanswered required question returns 422 and stays Draft."""
        with self.assertRaises(TransitionError) as ctx:
            self.service.submit_response(2)
        self.assertEqual(ctx.exception.status_code, 422)
        self.assertEqual(ctx.exception.details["missing_question_ids"], [1])
        self.assertEqual(self.service.get_response(2)["status"], "Draft")
        self.assertEqual(len(self.email.sent), 0)

    def test_tc3_closed_survey_rejected(self):
        """TC3 (BR-1 / UC2 ext 2a): Submitting to a Closed survey returns 409 and stays Draft."""
        with self.assertRaises(TransitionError) as ctx:
            self.service.submit_response(3)
        self.assertEqual(ctx.exception.status_code, 409)
        self.assertEqual(self.service.get_response(3)["status"], "Draft")

    def test_tc4_withdraw_after_review_rejected(self):
        """TC4 (BR-5): Reviewed is final; withdraw must be rejected with 409."""
        self.service.submit_response(1)
        self.service.review_response(1)
        with self.assertRaises(TransitionError) as ctx:
            self.service.withdraw_response(1)
        self.assertEqual(ctx.exception.status_code, 409)
        self.assertEqual(self.service.get_response(1)["status"], "Reviewed")

    def test_extension_2b_double_submit_rejected(self):
        """UC2 ext 2b / Lab 3 F2: Submitting an already Submitted response is rejected."""
        self.service.submit_response(1)
        with self.assertRaises(TransitionError) as ctx:
            self.service.submit_response(1)
        self.assertEqual(ctx.exception.status_code, 409)
        self.assertEqual(len(self.email.sent), 1)

    def test_extension_5a_email_failure_keeps_submitted(self):
        """UC2 ext 5a / Lab 4 ADR-001: Email failure does not roll back Submitted status."""
        self.email.fail = True
        result = self.service.submit_response(1)
        self.assertEqual(result["status"], "Submitted")
        self.assertFalse(result["email_sent"])
        self.assertIn("warning", result)
        self.assertEqual(self.service.get_response(1)["status"], "Submitted")


class TestHTTPAPI(unittest.TestCase):
    def setUp(self):
        os.environ["SURVEYFORM_QUIET"] = "1"
        self.server = create_server(host="127.0.0.1", port=0, db_path=":memory:")
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def _post(self, path: str, body: dict | None = None):
        data = json.dumps(body or {}).encode("utf-8")
        req = Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_http_submit_success_and_refused(self):
        code_ok, body_ok = self._post("/responses/1/submit")
        self.assertEqual(code_ok, 200)
        self.assertEqual(body_ok["status"], "Submitted")
        self.assertTrue(body_ok["email_sent"])

        code_refused, body_refused = self._post("/responses/2/submit")
        self.assertEqual(code_refused, 422)
        self.assertEqual(body_refused["missing_question_ids"], [1])


if __name__ == "__main__":
    unittest.main()
