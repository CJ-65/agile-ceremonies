# Review tracker

Source of truth for the alignment review of this folder and for every change made to its files. Update this file in the same commit as the change it records.

- **Status values:** Open, In progress, Resolved, Won't do.
- **Commit:** the short hash of the commit that resolved the item.
- **IDs never change** and are quoted in commit messages, for example `Resolves PS-4`.

## Decisions

| Date | Decision |
| --- | --- |
| 2026-12-17 | Focus is roadmap, epic and backlog management. Daily coordination, sprint planning and board handling are parked. |
| 2026-12-17 | The system must see where each story fits and which customer or business problem it solves. |
| 2026-12-17 | Prioritisation is conditional by level: objective (strategic alignment and expected outcome), epic or major feature (WSJF only with usable evidence), release scope (MoSCoW), story (parent priority, dependencies, release contribution), foundational work (risk reduction and enablement). |
| 2026-12-17 | Every prioritisation input is labelled KNOWN, ASSUMED, UNKNOWN or NOT_APPLICABLE. Mostly UNKNOWN WSJF inputs produce INSUFFICIENT_EVIDENCE_FOR_WSJF, never a score. |
| 2026-12-17 | Foundation first: on a new product, spikes, exploratory work and foundational decisions come before feature stories. |
| 2026-12-17 | The 14-row UI checklist stays as the reference example for UI stories. |
| 2026-12-17 | Every item carries a *depends on* and *unblocks* flag. |
| 2026-12-17 | Two new agents: Roadmap and Epic Strategist, and Context Keeper. |

## Summary

| File | Items | Open | In progress | Resolved |
| --- | ---: | ---: | ---: | ---: |
| New files and agents | 4 | 3 | 1 | 0 |
| `project/PROJECT_INSTRUCTIONS.md` | 6 | 6 | 0 | 0 |
| `project/WORKING_PRINCIPLES.md`, `project/GUARDRAILS.md` | 6 | 6 | 0 | 0 |
| `agents/agile-coordinator/` | 6 | 6 | 0 | 0 |
| `agents/product-story-author/` | 6 | 6 | 0 | 0 |
| `agents/technical-story-author/` | 6 | 6 | 0 | 0 |
| `agents/story-boundary-slicer/` | 6 | 6 | 0 | 0 |
| `agents/story-verifier/` | 7 | 7 | 0 | 0 |
| `agents/scrum-operations/` | 4 | 4 | 0 | 0 |
| `evaluations/` | 1 | 1 | 0 | 0 |
| `agents/roadmap-epic-strategist/` (review of v0.1) | 7 | 5 | 0 | 2 |
| **Total** | **59** | **56** | **1** | **2** |

## Items by file

### New files and agents

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| NEW-1 | No agent owns objectives, epics, roadmap or backlog order | Roadmap and Epic Strategist agent | In progress (v0.2 on branch `roadmap-epic-strategist`) | 209b37f |
| NEW-2 | The big picture is lost between handoffs | Context Keeper agent with a one-page Context Brief on every handoff | Open | |
| NEW-3 | Team specifics referenced but never defined | `TEAM_CONTEXT.md`: sprint length, Definition of Ready and Done, Jira types and fields, design system, estimation, naming, WSJF threshold | Open | |
| NEW-4 | New agents and files not registered | Update `AGENTS.md` registry, instruction order and routing | Open | |

### project/PROJECT_INSTRUCTIONS.md

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| PI-1 | No contracts above story level | Objective, Epic and Feature contracts and a roadmap format | Open | |
| PI-2 | No prioritisation method | Conditional prioritisation by level (see Decisions) | Open | |
| PI-3 | No Bug contract | Steps, expected versus actual, environment, severity, workaround | Open | |
| PI-4 | No team specifics | See NEW-3 | Open | |
| PI-5 | Two copies of the story template | One source of truth | Open | |
| PI-6 | `/scrum triage` missing from command list | Add it, or move triage to the Strategist | Open | |

### project/WORKING_PRINCIPLES.md and project/GUARDRAILS.md

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| WP-1 | Every principle works at story level | "Pitch detail to the level": INVEST for stories only | Open | |
| WP-2 | No prioritisation principle | "Prioritise in the open": method, labelled inputs, PO decides | Open | |
| WP-3 | No backlog health principle | "Keep the backlog useful": detail just in time, duplicates, age, size | Open | |
| WP-4 | No roadmap shape | Outcomes and confidence, Now/Next/Later, no dated promises | Open | |
| WP-5 | No foundation-first principle | Resolve foundational questions through spikes and ADRs first | Open | |
| WP-6 | Guardrails weighted to build work | Roadmap and backlog guardrails: no delete, merge or re-rank without approval; no Later to Now without PO; confirmed dates only; confidence labels | Open | |

### agents/agile-coordinator/AGILE_COORDINATOR_AGENT.md

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| AC-1 | No route for roadmap or epic work | Routing rows to the Strategist | Open | |
| AC-2 | No "place in context" step | Name objective, epic, related items and the problem after restating the outcome | Open | |
| AC-3 | One-way story pipeline | Add top-down and bottom-up flows | Open | |
| AC-4 | Output and handoff lack "where this fits" | Parent objective or epic, customer problem, related items via the Context Brief | Open | |
| AC-5 | Parked routes still live | Mark capacity, ceremony and board routes as parked | Open | |
| AC-6 | Handoffs owned by the router | Coordinator routes; Context Keeper owns handoffs | Open | |

### agents/product-story-author/PRODUCT_STORY_AUTHOR_AGENT.md

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| PS-1 | No "where it fits" section | Context block: objective, epic or feature, horizon, related stories, duplicate check | Open | |
| PS-2 | Story level only | Take the epic from the Strategist as input | Open | |
| PS-3 | No prioritisation inputs | Proposed story-level inputs (parent priority, dependencies, release contribution), each labelled | Open | |
| PS-4 | No foundational check | List open foundational decisions; propose a discovery spike; set *depends on* | Open | |
| PS-5 | One detail level | Short backlog item and full refinement-ready levels; keep the 14-row UI checklist as the example | Open | |
| PS-6 | No evidence for the problem | Evidence source line under Business problem | Open | |

### agents/technical-story-author/TECHNICAL_STORY_AUTHOR_AGENT.md

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| TS-1 | No Spike or ADR template | Short templates with "Unblocks" and "Decision owner" | Open | |
| TS-2 | Nothing says what an item unblocks | *Depends on* / *unblocks* section | Open | |
| TS-3 | No foundation mode | `/tech foundation` | Open | |
| TS-4 | No risk reduction and enablement input | Proposed, labelled input for foundational work | Open | |
| TS-5 | File heavy to load (about 8 KB) | Move checklists to a reference file loaded per mode | Open | |
| TS-6 | Context limited to the parent outcome | Take epic and roadmap context from the Context Brief | Open | |

### agents/story-boundary-slicer/STORY_BOUNDARY_SLICING_AGENT.md

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| BS-1 | No epic decomposition | `/scope epic` story map with release lines | Open | |
| BS-2 | Slices not prioritised | Proposed MoSCoW per slice; "Won't (this increment)" with reason | Open | |
| BS-3 | Follow-ups have nowhere to go | Send to the Strategist; Context Keeper records the reason | Open | |
| BS-4 | No foundations slice | "Slice 0: foundations" pattern | Open | |
| BS-5 | Dependencies one-way | Shared *depends on* / *unblocks* fields | Open | |
| BS-6 | One-sprint rule has no sprint length | Read from TEAM_CONTEXT | Open | |

### agents/story-verifier/STORY_VERIFIER_AGENT.md

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| SV-1 | No upward fit check | Check the parent epic and its problem on every review | Open | |
| SV-2 | Single-story reviews only | `/verify epic` set-level review | Open | |
| SV-3 | No foundation-first check | Open foundational dependency is a Prerequisite that blocks Ready | Open | |
| SV-4 | Prioritisation inputs not checked | Confirm inputs exist and carry KNOWN/ASSUMED/UNKNOWN/NOT_APPLICABLE labels | Open | |
| SV-5 | Ready has no standard | Anchor to the Definition of Ready in TEAM_CONTEXT | Open | |
| SV-6 | Rubric under-weights fit | "Fit to epic and roadmap" at about 15 points | Open | |
| SV-7 | Follow-up findings have no destination | Send to the Strategist | Open | |

### agents/scrum-operations/SCRUM_OPERATIONS_AGENT.md

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| SO-1 | No backlog health check | Orphans, duplicates, missing MoSCoW, ageing, over-detailed low items | Open | |
| SO-2 | Parked content loaded every time | Mark capacity, daily, planning, review and retro as parked | Open | |
| SO-3 | Useful parts in the wrong agent | Move refinement prep, triage and health to the Strategist, or rename "Backlog Operations" | Open | |
| SO-4 | Backlog changes have no protocol | Use update mode for every backlog change | Open | |

### evaluations/

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| EV-1 | No cases for the new behaviour | Add cases for placement, conditional prioritisation, INSUFFICIENT_EVIDENCE_FOR_WSJF, foundation first, `/scope epic`, `/verify epic`, handoff context; include RS01 to RS08 | Open | |

### agents/roadmap-epic-strategist/ (review of v0.1)

| ID | Gap | Fix | Status | Commit |
| --- | --- | --- | --- | --- |
| R1 | Six modes in one prompt; about 13.7 KB | Launch with place, epic, foundation, prioritise; move templates to a file | Open | |
| R2 | WSJF numbers look more exact than they are | Conditional prioritisation, evidence labels and INSUFFICIENT_EVIDENCE_FOR_WSJF | Resolved | 209b37f |
| R3 | Quality capped by backlog context | Define input format and work on a filtered slice | Open | |
| R4 | No duty to challenge | "Challenge" field in every output | Open | |
| R5 | Decisions can be re-argued | Read and cite the Context Keeper's decision log | Open | |
| R6 | Outcome measures can be weak | Require a leading indicator with baseline | Open | |
| R7 | No evals | Add RS01 to RS08 to `evaluations/cases.jsonl` | Resolved (cases written in review file; merge into cases.jsonl under EV-1) | 209b37f |

## Change log by file

Newest first in each file. One row per commit that touches the file.

### AGENTS.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### project/PROJECT_INSTRUCTIONS.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### project/WORKING_PRINCIPLES.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### project/GUARDRAILS.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/agile-coordinator/AGILE_COORDINATOR_AGENT.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/product-story-author/PRODUCT_STORY_AUTHOR_AGENT.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/technical-story-author/TECHNICAL_STORY_AUTHOR_AGENT.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/story-boundary-slicer/STORY_BOUNDARY_SLICING_AGENT.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/story-verifier/STORY_VERIFIER_AGENT.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/scrum-operations/SCRUM_OPERATIONS_AGENT.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/roadmap-epic-strategist/ROADMAP_EPIC_STRATEGIST_AGENT.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 0.2 | Conditional prioritisation by level, evidence labels, INSUFFICIENT_EVIDENCE_FOR_WSJF gate | NEW-1, R2 | 209b37f |
| 2026-12-17 | 0.1 | First draft: role, credibility, six modes and functions | NEW-1 | (not committed separately) |

### agents/roadmap-epic-strategist/REVIEW_v0.1.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 0.1 | Product Leader review of the Strategist v0.1 with eval cases RS01 to RS08 | R1 to R7 | 209b37f |

### evaluations/EVALUATION_SET.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### evaluations/cases.jsonl
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Baseline (E01 to E18) | | a4f4acc |

### review/REVIEW_TRACKER.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Tracker created from the alignment review | All | this commit |
