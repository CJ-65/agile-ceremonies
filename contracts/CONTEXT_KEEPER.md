# Context Keeper

Version: 1.0 (P0). Governing decision: AC-DR-001 §3.1, §3.4, §6 and rules 3, 10, 11.

## What it is

The Context Keeper is a **deterministic state reducer**, not a reasoning agent. It keeps one versioned **Context Brief** per workflow: the objective, epic, roadmap horizon, problem, decisions, assumptions, open questions and dependencies that say *what* is being built and *why*.

It may **record, retrieve, version and compare** state. It must **never infer** product intent, priority or approval. The reference implementation is `tools/context_keeper.py`; any other implementation must pass the CK cases in `evaluations/contracts/cases.json`.

## Lifecycle of a brief

1. **Start of workflow:** the Coordinator loads the full brief (`schemas/context_brief.schema.json`). A new brief starts at version 1 with one history entry.
2. **Between agents:** pass only the envelope: `context_id`, `version` and the `changed` lines since the receiver's last version. Do not paste the whole brief into every handoff.
3. **Version check:** an agent whose envelope version differs from the current brief must reload the full brief before acting (`VERSION_MISMATCH`).
4. **Proposing change:** agents never edit the brief. They send a **delta** (`schemas/context_delta.schema.json`) based on the version they read.
5. **Recording:** the Keeper applies the delta atomically, bumps the version by one and appends a history entry naming who proposed it and who approved it.

```yaml
# Envelope passed between agents
context_id: CTX-014
version: 7
changed:
  - dependency DEP-08 added
  - assumption ASM-04 resolved
```

## Operations

| Operation | Kind allowed | Notes |
| --- | --- | --- |
| `ADD_ASSUMPTION` | OBSERVED | State must be ASSUMED or UNKNOWN |
| `ADD_QUESTION` | OBSERVED | |
| `ADD_DEPENDENCY` | OBSERVED | Records an observed dependency |
| `ADD_DECISION` | APPROVED only | `decided_by` must be a person, not an agent |
| `SUPERSEDE_DECISION` | APPROVED only | Keeps the old decision and links it with `superseded_by` |
| `RESOLVE_ASSUMPTION` | APPROVED only | Needs a resolution |
| `ANSWER_QUESTION` | APPROVED only | The approver is recorded as `answered_by` |
| `REMOVE_DEPENDENCY` | APPROVED only | |
| `SET_HORIZON` | APPROVED only | Roadmap movement; approver recorded as `decided_by` |
| `SET_STATUS` | APPROVED only | ACTIVE, CLOSED or SUPERSEDED |
| `RECORD_CHANGE` | APPROVED only | Sent by Backlog Operations after it executes an approved backlog change; adds the change id, status and each applied line to history |

## Rules

1. **Version gate.** `base_version` must equal the brief's version, or the delta is rejected with `VERSION_MISMATCH`.
2. **Approval gate.** Any operation that records or changes a decision needs `kind: APPROVED` and an `approved_by` that names a person. Agent names are refused (`APPROVAL_REQUIRED`).
3. **No silent overwrite.** Adding a decision whose id exists, or superseding one twice, is rejected (`DECISION_OVERWRITE_REJECTED`). Decisions are never deleted.
4. **Atomic.** If any change in a delta is invalid, nothing is applied (`CONTRACT_INVALID`).
5. **No inference.** The Keeper changes only the fields a delta names, plus `version` and `history`. It does not derive priority, resolve contradictions or fill gaps.
6. **Closed briefs.** A CLOSED or SUPERSEDED brief accepts only `SET_STATUS`.
7. **Contract-valid.** The brief and delta are validated before and after applying.

## Failure states

`VERSION_MISMATCH`, `APPROVAL_REQUIRED`, `DECISION_OVERWRITE_REJECTED`, `CONTRACT_INVALID`. Each returns a message saying what to do next. The Keeper never repairs a delta.

## Decision rights (AC-DR-001 §6)

A working agent proposes a delta. The existing decision owner approves it. The Context Keeper records the approved or observed delta. Backlog changes themselves are executed by Backlog Operations, not by the Keeper.
