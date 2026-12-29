# Lab 3 — Behavior

## Sequence diagram: UC2 Submit Survey Response

```mermaid
sequenceDiagram
    actor User as Respondent
    participant Web as Web App
    participant API
    participant DB as Database
    participant Email as Email Service

    User->>Web: click Submit on draft
    Web->>API: POST /responses/{id}/submit
    API->>DB: load response, survey, required questions, answers
    DB-->>API: response, survey, questions, answers

    alt survey is not Open (BR-1) or response status != Draft
        API-->>Web: 409 Conflict (reason)
        Web-->>User: shows error message
    else required question is unanswered (BR-2)
        API-->>Web: 422 Unprocessable Entity (missing question IDs)
        Web-->>User: highlights missing required questions
    else all rules hold
        API->>DB: save answers, set status = Submitted, submitted_at
        DB-->>API: saved
        API->>Email: send confirmation email
        alt email delivered
            Email-->>API: 200 OK
            API-->>Web: 200 OK (response ID, submitted_at, email_sent = true)
            Web-->>User: shows confirmation screen
        else Email Service fails or times out
            Email-->>API: error / timeout
            API-->>Web: 200 OK (response ID, submitted_at, email_sent = false)
            Web-->>User: shows confirmation with email warning
        end
    end
```

How it follows the use case:

| Use case | In the diagram |
|---|---|
| steps 1–3 | `User->>Web` click Submit, `Web->>API` `POST /responses/{id}/submit`, `API->>DB` load response, survey, required questions, and answers |
| extensions 2a, 2b | first `alt` branch (`409 Conflict` when survey is not `Open` or response is not `Draft`) |
| extension 3a | second `alt` branch (`422 Unprocessable Entity` listing missing required questions) |
| steps 4–6 | third `alt` branch: `API->>DB` save `Submitted` + `submitted_at`, `API->>Email` send confirmation, `API-->>Web` `200 OK` (`email_sent = true`) |
| extension 5a | nested `else` branch when `Email Service` fails: response remains `Submitted`, `API-->>Web` returns `200 OK` with `email_sent = false` |

## State machine: Response

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Draft : start
    Draft --> Submitted : submit [survey is Open & all required answered] / send confirmation email
    Draft --> Withdrawn : withdraw
    Submitted --> Reviewed : review
    Submitted --> Withdrawn : withdraw [survey is Open]
    Reviewed --> [*]
    Withdrawn --> [*]
```

The states are the values of the `ResponseStatus` enumeration in the [class diagram](../2-structure/README.md).

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the user gets an
error, nothing changes), **ignore** (nothing changes, no error) or **n/a** (the event cannot occur in this state).
No cell stays empty.

| State \ Event | submit | review | withdraw |
|---|---|---|---|
| **Draft** | → Submitted, if survey is Open (BR-1) and all required questions are answered (BR-2); else reject | reject | → Withdrawn |
| **Submitted** | reject | → Reviewed | → Withdrawn, if survey is Open (BR-4); else reject |
| **Reviewed** | reject | reject | reject |
| **Withdrawn** | reject | reject | reject |

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | `Submitted × withdraw` | We had not specified whether a respondent could withdraw a submitted response after the survey closes. | Allow withdrawal from `Submitted` only while the survey is still `Open`; added the `[survey is Open]` guard to the state diagram and recorded it as `BR-4`. |
| **F2** | `Submitted × submit` | A repeated click on Submit could overwrite `submitted_at` or send duplicate confirmation emails. | Reject `submit` in any state other than `Draft` (matches UC2 extension `2b`). |

## Tests that follow from the model

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | `start` → `submit` (survey `Open`, all required answered) | status becomes `Submitted`, `submitted_at` is set, confirmation email dispatched | main path (`Draft → Submitted`) |
| TC2 | `start` → `submit` (required question unanswered) | `reject` (422), status remains `Draft` | `Draft × submit` guard fails (`BR-2`) |
| TC3 | `start` → `submit` (survey `Closed`) | `reject` (409), status remains `Draft` | `Draft × submit` guard fails (`BR-1`) |
| TC4 | `start` → `submit` → `review` → `withdraw` | `reject` (409), status remains `Reviewed` | `Reviewed × withdraw` final state (`BR-5`) |
