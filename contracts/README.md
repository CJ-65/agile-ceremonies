# Contracts

The canonical contracts every agent and tool uses (AC-DR-001 P0). Agents must produce and consume these shapes. They must not invent fields or read a missing field as a value.

| File | What it defines |
| --- | --- |
| `enums.json` | Every controlled value: evidence labels, dependency values, horizons, statuses, prioritisation methods, failure states |
| `schemas/common.schema.json` | Shared parts: labelled value, problem, dependency list, assumption, decision, foundational unknown, base item fields |
| `schemas/objective.schema.json` … `adr.schema.json` | Objective, Epic, Feature, Story, Spike, Bug and ADR |
| `schemas/context_brief.schema.json`, `context_delta.schema.json` | The versioned Context Brief and the deltas that change it |
| `schemas/backlog_change.schema.json` | An approved backlog change and its operations (Backlog Operations) |
| `schemas/strategist_output.schema.json` | The Roadmap and Epic Strategist's output: one mode, a challenge, the decision needed, no decisions taken |
| `schemas/epic_map.schema.json` | The slicer's `/scope epic` output: backbone, slices on release lines, MoSCoW per release, gated foundations slices |
| `templates/story.md` | The one human-readable story layout, mapped field by field to the story schema |
| `templates/strategist.md` | How a Strategist output is rendered for the Product Owner |
| `templates/spike.md`, `templates/adr.md` | How a Spike and an ADR are rendered, including the `foundation_basis` (why now, risk reduction, enablement) |
| `CONTEXT_KEEPER.md` | Rules of the deterministic Context Keeper |
| `tools/validate.py` | Contract check plus the deterministic Ready rules |
| `tools/context_keeper.py` | Reference Context Keeper: apply, envelope, compare |
| `tools/backlog_change.py` | Preview, check and apply an approved Backlog Change |
| `tools/strategist_check.py` | Strategist output check: mode, context version, recorded decisions, WSJF gate, foundation gate, dates, consistency |
| `tools/epic_map_check.py` | Epic map check: backbone coverage, references, no slice scores, WONT reasons, MoSCoW and release dependencies, foundation gate |

## Labelled values

A fact the system might not have is a labelled value: `{"value": …, "state": KNOWN | ASSUMED | UNKNOWN | NOT_APPLICABLE}`. A missing fact is `{"value": null, "state": "UNKNOWN"}`. A value labelled UNKNOWN, or an empty value labelled KNOWN, fails validation (`LABEL_INCONSISTENT`).

## Dependencies

`depends_on` and `unblocks` are always present. They hold `NONE`, `UNKNOWN` or a non-empty list of item ids. A missing field is a contract error, not NONE. `UNKNOWN` blocks Ready when `dependency_knowledge_required` is true.

## Ready rules checked by `validate.py`

| Code | Rule |
| --- | --- |
| `NEEDS_CONTEXT` | Ready item lacks its objective or epic, or its problem evidence is UNKNOWN |
| `DEPENDENCY_UNKNOWN_BLOCKS_READY` | `depends_on` is UNKNOWN and dependency knowledge is required |
| `BLOCKING_DEPENDENCY_UNRESOLVED` | A dependency in the set is not DONE (with `--set`) |
| `ORPHAN_REFERENCE` | A parent or dependency id does not exist in the set (with `--set`) |
| `FOUNDATION_BLOCKER_UNRESOLVED` | An unresolved foundational unknown meets a gate criterion |
| `FOUNDATION_ASSUMPTION_UNRECORDED` | A non-blocking unknown names no reversible slice |
| `UNOWNED_UNKNOWN` | An UNKNOWN assumption on a Ready item has no owner |
| `INSUFFICIENT_EVIDENCE_FOR_WSJF` | WSJF used with two or more UNKNOWN inputs, or UNKNOWN job size |
| `WSJF_CONFIDENCE_OVERSTATED` | More than half the WSJF inputs are ASSUMED but confidence is not LOW |
| `SCORE_WITHOUT_WSJF` | A score is given without the WSJF method |
| `APPROVAL_REQUIRED` | An ADR is ACCEPTED without a named human decider |
| `FOUNDATION_GATE_MISAPPLIED` | A Spike or ADR from `/tech foundation` resolves no unknown that meets a gate criterion |
| `SPIKE_UNBOUNDED` | A foundation spike has an UNKNOWN timebox |
| `ADR_OPTIONS_MISSING` | A foundation ADR compares fewer than two options |
| `CONTRACT_INVALID` | The item does not match its schema |

Judgement gates (are the criteria testable, is the slice good, does the team Definition of Ready hold) stay with the Story Verifier.

## Run

```sh
python3 contracts/tools/validate.py path/to/item.json
python3 contracts/tools/validate.py --set path/to/backlog.json
python3 evaluations/contracts/run_contract_evals.py -v
```

Python 3.9 or later, standard library only.

## Changing a contract

Change a contract only through a review tracker item. Update the schema, `enums.json` if needed, the eval cases and the tracker in the same commit.
