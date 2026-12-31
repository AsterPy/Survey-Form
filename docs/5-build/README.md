# Lab 5 — Build and check

## What was built

`UC2 Submit Survey Response` is implemented end-to-end from the Python HTTP API down to the SQLite database, including the `Response` state machine, a simulated `Email Service`, and automated tests.

| File | What it is | Model it follows |
|---|---|---|
| `src/state_machine.py` | `ResponseStatus` enum and the single `transition()` function deciding all state transitions | Lab 2 class diagram (`ResponseStatus`); Lab 3 state machine & state-event table |
| `src/db.py` | SQLite schema (`surveys`, `questions`, `responses`, `answers`) and sample seed data | Lab 2 ERD; Lab 4 Database container |
| `src/email_service.py` | Simulated external `Email Service` with a failure toggle | Lab 1 supporting actor; Lab 4 external system |
| `src/service.py` | Business logic for `UC2 Submit Survey Response`, `review`, and `withdraw` | Lab 1 UC2 spec; Lab 3 sequence diagram; Lab 4 `ADR-001` |
| `src/app.py` | HTTP API (`POST /responses/{id}/submit`, `/review`, `/withdraw`, `GET /responses/{id}`) | Lab 3 sequence diagram; Lab 4 API container |
| `tests/test_uc2.py` | Automated tests for `TC1`–`TC4`, extension `2b`, `ADR-001`/`5a`, and HTTP endpoints | Lab 3 test table (`TC1`–`TC4`); Lab 1 extensions; Lab 4 `ADR-001` |

## How to run it

Requires **Python 3.10+** (uses only the Python standard library — `sqlite3`, `http.server`, `unittest` — no extra packages needed). Run commands from the project root directory:

```bash
python3 -m src.app
```

```bash
python3 -m unittest discover -s tests -v
```

**Example 1 — Main success scenario (`UC2`, Response 1 on Open survey with required question answered):**

```bash
curl -i -X POST http://127.0.0.1:8000/responses/1/submit
```

```http
HTTP/1.0 200 OK
Content-Type: application/json

{"id": 1, "status": "Submitted", "submitted_at": "2026-12-31T10:20:00+00:00", "email_sent": true}
```

**Example 2 — Refused submission (`UC2` extension `3a` / `BR-2`, Response 2 missing required question 1):**

```bash
curl -i -X POST http://127.0.0.1:8000/responses/2/submit
```

```http
HTTP/1.0 422 Unprocessable Entity
Content-Type: application/json

{"error": "Required questions are unanswered (BR-2)", "missing_question_ids": [1]}
```

## The state machine in the code

All state transitions are decided in one function: `transition()` in [src/state_machine.py](../../src/state_machine.py).

```python
def transition(current: str, event: str, *, survey_open: bool = False, all_required_answered: bool = False) -> str:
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
```

## Code against the models

Each row compares one thing in the models with the code. **Convergence** — the code is as designed.
**Divergence** — the code has something the models do not. **Absence** — the models have something the code does not.
Every difference has a decision: fix the code, fix the model, or accept it with a reason.

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | Lab 2 ERD: 4 tables (`surveys`, `questions`, `responses`, `answers`) with FKs | `src/db.py` creates the exact same 4 tables with `PRAGMA foreign_keys = ON` and `UNIQUE(response_id, question_id)` | **Convergence** | Keep as-is — code matches the ERD. |
| 2 | Lab 3 state machine & table: 4 states (`Draft`, `Submitted`, `Reviewed`, `Withdrawn`), 3 events, guards `BR-1`, `BR-2`, `BR-4`, `BR-5` | `transition()` in `src/state_machine.py` enforces all 12 cells identically | **Convergence** | Keep as-is — single place in code matches the state-event table. |
| 3 | Lab 4 `ADR-001` & Lab 1 ext `5a`: commit `Submitted` before calling `Email Service`; keep `Submitted` if email fails | `src/service.py` commits SQLite before `email_service.send_confirmation()` and returns `200 OK` with `email_sent = false` on error (tested in `tests/test_uc2.py`) | **Convergence** | Keep as-is — verified by automated test. |
| 4 | Lab 2 ERD uses logical types `boolean is_required` and `datetime submitted_at` | `src/db.py` uses SQLite types `INTEGER` (`0`/`1`) and `TEXT` (ISO-8601 UTC string) | **Divergence** | Accept — SQLite has no native boolean or datetime column types; logical ERD types remain clearer. |
| 5 | Lab 4 Container view includes `Web App` (HTML/JS) and Lab 1 includes `UC1`, `UC4`, `UC5` | Only the Python `API`, `Database`, and simulated `Email Service` for `UC2` (plus `review`/`withdraw` endpoints) are implemented | **Absence** | Accept — Lab 5 scope is a vertical slice of the main use case (`UC2`), not the full frontend or survey builder. |
| 6 | Lab 1 `README.md` rule `BR-3` (at most one active response per respondent per survey) | Not enforced in `submit_response()` because `UC2` operates on an existing `Draft` rather than creating new responses | **Absence** | Accept — `BR-3` applies to `UC1` (creating a draft), which is outside Lab 5's `UC2` slice. |

**What the comparison showed.** The core vertical slice (`UC2`, database schema, state machine, and `ADR-001`) matches the models closely with no accidental drift. Every difference is either an intentional SQLite storage detail (`INTEGER`/`TEXT`) or a feature outside the Lab 5 `UC2` scope (`Web App`, `UC1`/`UC4`/`UC5`, and draft-creation rule `BR-3`).
