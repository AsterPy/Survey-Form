# Lab 4 — Architecture

The model is one text file: [workspace.dsl](workspace.dsl) (Structurizr DSL). Both pictures below are **views of that
one model**, exported from it.

## System context view

![System context view](context.svg)

## Container view

![Container view](containers.svg)

| Container | Technology | What it is responsible for |
|---|---|---|
| **Web App** | HTML, JavaScript | Renders surveys, lets Respondents edit/submit/withdraw drafts, and lets Form Creators create surveys and review responses |
| **API** | Python | Enforces business rules (`BR-1`–`BR-5`), executes the `Response` state machine, persists data, and sends confirmation emails via `Email Service` |
| **Database** | SQLite | Persists `surveys`, `questions`, `responses`, and `answers` tables defined in Lab 2 |

## ADR-001 — Commit the submitted response before calling Email Service

**Status:** accepted

**Context.** In `UC2 Submit Survey Response` (steps 4–5 and extension `5a`, Lab 1) and the Lab 3 sequence diagram, the API updates the response to `Submitted` in `Database` and sends a confirmation email through the external `Email Service`. Because `Email Service` is an external dependency over HTTPS, it can time out or fail independently of our database. Rolling back the submission on an email error would lose a valid response that already passed `BR-1` and `BR-2`.

**Decision.** The API commits the `Submitted` status and `submitted_at` timestamp to `Database` first, and only then calls `Email Service`. If `Email Service` fails or times out, the API does not roll back the database change; it logs the failure and returns `200 OK` with `email_sent = false` so the `Web App` can warn the Respondent.

**Consequences.**

- ✓ Valid respondent submissions are never lost or rejected because of an external email outage.
- ✗ A respondent may occasionally miss a confirmation email until a background retry mechanism is added later.

**Alternatives that were rejected.**

- *Roll back the database transaction when Email Service fails:* rejected because it couples core data persistence to an external service's uptime and frustrates respondents.
- *Introduce a dedicated message queue (e.g., RabbitMQ / Redis) for async email delivery:* rejected as unnecessary operational complexity for the current single-API, SQLite-backed scope.
