# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| **Respondent** | primary, a person | Fill out open surveys, save drafts, submit completed responses, and withdraw unreviewed responses |
| **Form Creator** | primary, a person | Create and publish surveys with required/optional questions, close surveys, and review submitted responses |
| **Email Service** | supporting, an external system | Delivers submission confirmation emails to respondents after a response is submitted |

## Use case specification: UC2 Submit Survey Response

| Field | Content |
|---|---|
| **Primary actor** | Respondent |
| **Level** | user goal |
| **Precondition** | A `Draft` response exists for the Respondent and survey, with the Respondent's email address recorded. |
| **Success guarantee** | The `Response` is stored in the database with status `Submitted` and a `submitted_at` timestamp, all answers are persisted, and a confirmation email request has been dispatched to `Email Service`. |

**Main success scenario**

1. The Respondent reviews their `Draft` response and clicks **Submit**.
2. The System verifies that the survey is `Open` (BR-1) and that the response status is `Draft`.
3. The System validates that every required question in the survey has a non-empty answer (BR-2).
4. The System persists the answers, changes the response status from `Draft` to `Submitted`, and records `submitted_at`.
5. The System calls `Email Service` to send a submission confirmation email to the Respondent.
6. The System displays a confirmation screen with the response ID and timestamp.

**Extensions**

- **2a.** The survey is not `Open` (closed or unpublished, BR-1):
  The System rejects the submission with a message stating that the survey is closed and leaves the response in `Draft`. The use case ends.
- **2b.** The response is not in `Draft` status (already `Submitted`, `Reviewed`, or `Withdrawn`):
  The System rejects the request without changing any data. The use case ends.
- **3a.** One or more required questions are unanswered (BR-2):
  The System highlights the missing required questions and keeps the response in `Draft`. The Respondent enters the missing answers and the use case continues at step 1.
- **5a.** `Email Service` fails or times out:
  The System keeps the response `Submitted` in the database, logs the email delivery error, and displays the confirmation screen with a notice that the confirmation email could not be sent. The use case ends.

**Words used above.**
- **Open survey** — a survey published by a Form Creator and not yet closed.
- **Required question** — a question that must have a non-whitespace answer before submission.
- **Draft response** — a Respondent's saved, unsubmitted response record.
