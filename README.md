# SurveyForm

SurveyForm is a web platform for creating online surveys, collecting responses, and reviewing results. Form Creators design surveys with required and optional questions, publish them, and review submitted responses, while Respondents fill out open surveys, save drafts, and submit their answers. Today, teams often collect feedback through messy email threads or shared spreadsheets where answers get overwritten, required fields are skipped, and it is hard to track who has already responded. SurveyForm solves this by enforcing required-question validation, tracking each response through a clear life cycle, and sending automatic confirmation emails upon submission.

| | |
|---|---|
| **Author** | Mylian Oleksandr, IPZ-32 |
| **Roles** | Form Creator, Respondent |
| **Main use case** | UC2 Submit Survey Response |
| **Entity with a life cycle** | Response: Draft -> Submitted -> Reviewed or Withdrawn |
| **External system** | Email Service  |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

The rules of your subject area that the system must keep, whoever uses it.

| # | Rule |
|---|---|
| BR-1 | A response can be created, edited, or submitted only while its survey is Open (published and not closed). |
| BR-2 | A response can transition to Submitted only when every required question in the survey has a non-empty answer. |
| BR-3 | A respondent can have at most one active response (Draft or Submitted) per survey. |
| BR-4 | A Submitted response can be Withdrawn by the Respondent only while its survey is still Open. |
| BR-5 | Reviewed and Withdrawn are final states — no further edits or state transitions are allowed. |

<!-- Everything marked TODO is yours to replace. When a lab is finished, no TODO is left on its page. -->
