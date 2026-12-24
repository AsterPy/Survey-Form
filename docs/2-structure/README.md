# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR
    class Survey {
        title
        description
        status : SurveyStatus
    }
    class SurveyStatus {
        <<enumeration>>
        Draft
        Open
        Closed
    }
    class Question {
        prompt
        isRequired
        position
    }
    class Response {
        respondentEmail
        status : ResponseStatus
        submittedAt
    }
    class ResponseStatus {
        <<enumeration>>
        Draft
        Submitted
        Reviewed
        Withdrawn
    }
    class Answer {
        value
    }

    Survey "1" -- "1..*" Question : contains
    Survey "1" -- "0..*" Response : collects
    Response "1" -- "0..*" Answer : includes
    Question "1" -- "0..*" Answer : answered by
    Survey ..> SurveyStatus
    Response ..> ResponseStatus
```

How to read it:

- A `Survey` contains one or more `Question`s; each `Question` belongs to exactly one `Survey`.
- A `Survey` collects zero or more `Response`s; each `Response` belongs to exactly one `Survey`.
- A `Response` includes zero or more `Answer`s; each `Answer` belongs to exactly one `Response`.
- A `Question` is answered by zero or more `Answer`s; each `Answer` refers to exactly one `Question`.

A rule that the diagram cannot show: a `Response` can be created, edited, or submitted only while its `Survey` is `Open` (BR-1), all required `Question`s must have a non-empty `Answer` before `Response` becomes `Submitted` (BR-2), and a respondent can have at most one active (`Draft` or `Submitted`) `Response` per `Survey` (BR-3).

## ERD

```mermaid
erDiagram
    surveys ||--|{ questions : contains
    surveys ||--o{ responses : collects
    responses ||--o{ answers : includes
    questions ||--o{ answers : "answered by"

    surveys {
        integer id PK
        text title
        text description
        text status
    }
    questions {
        integer id PK
        integer survey_id FK
        text prompt
        boolean is_required
        integer position
    }
    responses {
        integer id PK
        integer survey_id FK
        text respondent_email
        text status
        datetime submitted_at
    }
    answers {
        integer id PK
        integer response_id FK
        integer question_id FK
        text value
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| classes `Survey`, `Question`, `Response`, `Answer` | tables `surveys`, `questions`, `responses`, `answers` | each domain class becomes a table with a plural, lower-case `snake_case` name and a surrogate `id PK` |
| camelCase attributes (e.g., `isRequired`, `respondentEmail`, `submittedAt`) | `snake_case` columns (`is_required`, `respondent_email`, `submitted_at`) | class attributes become typed columns in lower-case `snake_case` |
| enumerations `SurveyStatus`, `ResponseStatus` | `surveys.status`, `responses.status` (`text`) | an enumeration becomes a constrained `text` column storing one of the enum values |
| `Survey "1" -- "1..*" Question` | `questions.survey_id` FK | one-to-many: the foreign key is placed on the "many" side (`questions`) |
| `Survey "1" -- "0..*" Response` | `responses.survey_id` FK | one-to-many: the foreign key is placed on the "many" side (`responses`) |
| `Response "1" -- "0..*" Answer` and `Question "1" -- "0..*" Answer` | `answers.response_id` FK, `answers.question_id` FK | each one-to-many association places a foreign key on `answers` (with a unique `(response_id, question_id)` pair so a response answers each question at most once) |

**A rule the ERD cannot express — and where it will be enforced:**

- **BR-2** (*every required question in the survey must have a non-empty answer before a response transitions to `Submitted`*) cannot be expressed by a plain `NOT NULL` or foreign-key constraint in the ERD, because a `Draft` response is allowed to have missing or empty answers until submission. It will be enforced in the **API business logic** (inside the `UC2 Submit Survey Response` handler / state-transition guard) before updating `responses.status` to `Submitted`.
- Similarly, **BR-1** (*a response can only be edited or submitted while its parent `Survey` is `Open`*) spans two tables and depends on status values, so it will also be enforced in the **API** before writing to the database.
