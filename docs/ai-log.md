# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — 2026-12-23

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Asked about the basic rules for use case diagrams and specifications, and got brief feedback on my draft. |
| **What I accepted** | Cleaned up extension numbering (`2a`, `2b`, `3a`, `5a`) and added an extension for `Email Service` failure. |
| **What I rejected, and why** | Kept the system as a simple survey form without AI features to avoid unnecessary complexity. |

## Lab 2 — 2026-12-24

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Asked about the basic rules for mapping a class diagram to an ERD and checked my draft. |
| **What I accepted** | Kept `Question` and `Answer` as separate entities and noted why `BR-2` is checked in the API, not just the ERD. |
| **What I rejected, and why** | Skipped adding a separate `User` table since it is not needed for `UC2`. |

## Lab 3 — 2026-12-29

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Asked how sequence diagrams and state-event tables work and checked my draft. |
| **What I accepted** | Added the email failure branch and the `[survey is Open]` guard on `Submitted × withdraw`. |
| **What I rejected, and why** | Kept `Reviewed` and `Withdrawn` final without a reopen transition to keep it simple. |

## Lab 4 — 2026-12-31

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Asked about C4 views and ADR format and checked my draft. |
| **What I accepted** | Tied `ADR-001` to saving `Submitted` before calling `Email Service`. |
| **What I rejected, and why** | Skipped adding a message queue container to keep the architecture simple. |

## Lab 5 — 2026-12-31

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Asked how to organize the Python + SQLite code for `UC2` and the comparison table, and checked my code. |
| **What I accepted** | Put all state transitions in one `transition()` function and added a test for email failure. |
| **What I rejected, and why** | Used only Python's standard library instead of extra frameworks to keep setup simple. |
