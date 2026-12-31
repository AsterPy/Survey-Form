import sqlite3

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS surveys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL CHECK (status IN ('Draft', 'Open', 'Closed'))
);

CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    survey_id INTEGER NOT NULL REFERENCES surveys(id),
    prompt TEXT NOT NULL,
    is_required INTEGER NOT NULL CHECK (is_required IN (0, 1)),
    position INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    survey_id INTEGER NOT NULL REFERENCES surveys(id),
    respondent_email TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('Draft', 'Submitted', 'Reviewed', 'Withdrawn')),
    submitted_at TEXT
);

CREATE TABLE IF NOT EXISTS answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    response_id INTEGER NOT NULL REFERENCES responses(id),
    question_id INTEGER NOT NULL REFERENCES questions(id),
    value TEXT NOT NULL DEFAULT '',
    UNIQUE (response_id, question_id)
);
"""


def connect(db_path: str = "surveyform.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_SQL)
    conn.commit()


def seed_sample_data(conn: sqlite3.Connection) -> None:
    count = conn.execute("SELECT COUNT(*) FROM surveys").fetchone()[0]
    if count > 0:
        return

    # Survey 1: Open survey with 1 required and 1 optional question
    conn.execute(
        "INSERT INTO surveys (id, title, description, status) VALUES (1, ?, ?, 'Open')",
        ("Course Feedback", "End-of-semester feedback survey"),
    )
    conn.execute(
        "INSERT INTO questions (id, survey_id, prompt, is_required, position) VALUES (1, 1, ?, 1, 1)",
        ("How would you rate the course?",),
    )
    conn.execute(
        "INSERT INTO questions (id, survey_id, prompt, is_required, position) VALUES (2, 1, ?, 0, 2)",
        ("Any additional comments?",),
    )

    # Response 1: Complete Draft (ready for happy-path UC2)
    conn.execute(
        "INSERT INTO responses (id, survey_id, respondent_email, status) VALUES (1, 1, ?, 'Draft')",
        ("alice@example.com",),
    )
    conn.execute(
        "INSERT INTO answers (response_id, question_id, value) VALUES (1, 1, '5/5 — very clear')"
    )

    # Response 2: Incomplete Draft (missing required question 1 -> 422)
    conn.execute(
        "INSERT INTO responses (id, survey_id, respondent_email, status) VALUES (2, 1, ?, 'Draft')",
        ("bob@example.com",),
    )

    # Survey 2: Closed survey with a Draft response (-> 409)
    conn.execute(
        "INSERT INTO surveys (id, title, description, status) VALUES (2, ?, ?, 'Closed')",
        ("Archived Survey", "Already closed"),
    )
    conn.execute(
        "INSERT INTO questions (id, survey_id, prompt, is_required, position) VALUES (3, 2, ?, 1, 1)",
        ("Your feedback?",),
    )
    conn.execute(
        "INSERT INTO responses (id, survey_id, respondent_email, status) VALUES (3, 2, ?, 'Draft')",
        ("carol@example.com",),
    )
    conn.execute(
        "INSERT INTO answers (response_id, question_id, value) VALUES (3, 3, 'Great!')"
    )
    conn.commit()
