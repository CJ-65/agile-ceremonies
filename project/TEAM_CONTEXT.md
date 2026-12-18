# Team Context

Version: 0.1 (P0 skeleton). Resolves the structure for NEW-3 and PI-4. Values marked **UNKNOWN** are for the Product Owner to fill; agents must treat them as UNKNOWN and never guess them.

## Team

| Field | Value | State |
| --- | --- | --- |
| Product Owner | Chandan | KNOWN |
| Team name | | UNKNOWN |
| Technical decision owner | | UNKNOWN |
| Security and data decision owner | | UNKNOWN |
| Sprint length | | UNKNOWN |
| Backlog tool | | UNKNOWN |
| Item id convention | OBJ-n, EPIC-n, FEAT-n, STORY-n, SPIKE-n, BUG-n, ADR-n (contract default) | ASSUMED |

## Current focus

Roadmap, epic and backlog management (decided 2026-12-17). Daily coordination, sprint planning, capacity and board handling are **parked**: requests for them return `ROUTE_PARKED`.

## Definition of Ready

A backlog item is Ready only when every gate holds. Gates 1 to 7 come from AC-DR-001 §3.6 and apply to every team. Gate 8 holds this team's own additions.

| # | Gate | Checked by |
| --- | --- | --- |
| 1 | Parent context exists: the item names its Objective and Epic, and both exist | `validate.py` (NEEDS_CONTEXT, ORPHAN_REFERENCE) |
| 2 | The problem and its evidence are stated; evidence is not UNKNOWN | `validate.py` (NEEDS_CONTEXT) |
| 3 | Acceptance criteria are present and testable | Schema (present); Story Verifier (testable) |
| 4 | Blocking dependencies are resolved: none UNKNOWN where knowledge is required, none not Done | `validate.py` |
| 5 | Material foundational blockers are resolved; minor ones name a reversible slice | `validate.py` |
| 6 | Required assumptions are labelled, and every UNKNOWN has an owner | Schema and `validate.py` |
| 7 | This Definition of Ready is satisfied, including gate 8 | Story Verifier |
| 8 | Team additions: | UNKNOWN |

A quality score never overrides a failed gate. Only the Product Owner may approve an exception, and the exception is recorded as a decision in the Context Brief.

## Thresholds

| Setting | Value | State |
| --- | --- | --- |
| WSJF evidence gate | INSUFFICIENT when 2 or more of 4 inputs are UNKNOWN, or job size is UNKNOWN | KNOWN (AC-DR-001 §3.2, Strategist v0.2) |
| WSJF low-confidence trigger | More than half the inputs ASSUMED | KNOWN |
| Story size limit | Fits one sprint, including testing | KNOWN (Working Principle 5) |

## Definition of Done

UNKNOWN. Add the team's Definition of Done here before P2 story authoring.
