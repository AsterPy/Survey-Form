from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import re

from src.db import connect, init_db, seed_sample_data
from src.email_service import EmailService
from src.service import NotFoundError, SurveyService
from src.state_machine import TransitionError


def make_handler(service: SurveyService):
    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _read_json_body(self) -> dict:
            length = int(self.headers.get("Content-Length", "0"))
            if length == 0:
                return {}
            raw = self.rfile.read(length).decode("utf-8")
            return json.loads(raw) if raw.strip() else {}

        def do_GET(self) -> None:
            match = re.fullmatch(r"/responses/(\d+)", self.path)
            if not match:
                self._send_json(404, {"error": "Not found"})
                return
            try:
                data = service.get_response(int(match.group(1)))
                self._send_json(200, data)
            except NotFoundError as err:
                self._send_json(404, {"error": str(err)})

        def do_POST(self) -> None:
            match = re.fullmatch(r"/responses/(\d+)/(submit|review|withdraw)", self.path)
            if not match:
                self._send_json(404, {"error": "Not found"})
                return
            response_id = int(match.group(1))
            action = match.group(2)
            try:
                if action == "submit":
                    payload = self._read_json_body()
                    result = service.submit_response(response_id, payload.get("answers"))
                elif action == "review":
                    result = service.review_response(response_id)
                else:
                    result = service.withdraw_response(response_id)
                self._send_json(200, result)
            except NotFoundError as err:
                self._send_json(404, {"error": str(err)})
            except TransitionError as err:
                body = {"error": err.message, **err.details}
                self._send_json(err.status_code, body)
            except json.JSONDecodeError:
                self._send_json(400, {"error": "Invalid JSON body"})

        def log_message(self, format: str, *args) -> None:
            # Keep test output clean unless verbose logging is enabled
            if os.environ.get("SURVEYFORM_QUIET") != "1":
                super().log_message(format, *args)

    return Handler


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    db_path: str = "surveyform.db",
    email_service: EmailService | None = None,
) -> ThreadingHTTPServer:
    conn = connect(db_path)
    init_db(conn)
    seed_sample_data(conn)
    service = SurveyService(conn, email_service or EmailService())
    return ThreadingHTTPServer((host, port), make_handler(service))


if __name__ == "__main__":
    server = create_server()
    print("SurveyForm API listening on http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
