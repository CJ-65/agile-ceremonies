# Review tracker

Source of truth for the alignment review of this folder and every change made to its files. The governing decision is [AC-DR-001](AC-DR-001_review_verdict_and_settlement.md) (17 December 2026). Update this file in the same commit as the change it records, and quote item IDs in the commit message, for example `Resolves PS-4`.

## How an item is resolved

Per AC-DR-001 §10, an item is **Resolved** only when all three are true:

1. the contract or implementation is updated (**Contract**);
2. its evaluation passes (**Eval**);
3. evidence is recorded: changed file, test result or approved decision (**Evidence**).

Status values: Open, In progress, Resolved, Deferred. Disposition comes from AC-DR-001: Accepted, Accepted with modification, Deferred.

## Implementation sequence

Canonical contracts → deterministic context state → bounded orchestration → specialist agents → verification gates → controlled backlog mutation → evaluations and observability.

| Phase | Goal | Exit condition |
| --- | --- | --- |
| P0 | Build the deterministic substrate | Specialist agents consume the same contracts without inventing fields or reading missing state differently |
| P1 | Build the control plane | A request can be placed, routed and handed off without losing product context or granting unauthorised decision rights |
| P2 | Upgrade product-work generation | The system can decompose an epic, expose foundational risk, author its items and verify the set as a path to the outcome |
| P3 | Quality and optimisation | The workflow is efficient and its new behaviour is protected by repeatable evaluations |
| Deferred | Outside the current focus | Revisit when sprint planning or bug work becomes active |


## Summary by phase

| Phase | Items | Open | In progress | Resolved | Deferred |
| --- | ---: | ---: | ---: | ---: | ---: |
| P0 | 13 | 0 | 6 | 7 | 0 |
| P1 | 27 | 23 | 3 | 1 | 0 |
| P2 | 16 | 15 | 1 | 0 | 0 |
| P3 | 5 | 4 | 1 | 0 | 0 |
| Deferred | 3 | 0 | 0 | 0 | 3 |
| **Total** | **64** | **42** | **11** | **8** | **3** |

### Items in each phase

- **P0:** NEW-2, NEW-3, PI-1, PI-4, PI-5, WP-1, WP-5, WP-6, AC-5, TS-2, BS-5, SV-5, SO-2
- **P1:** NEW-1, NEW-4, PI-2, WP-2, WP-3, WP-4, AC-1, AC-2, AC-3, AC-4, AC-6, PS-1, PS-2, TS-6, BS-3, SO-4, R1, R2, R3, R4, R5, R6, R8, R9, R10, R11, R12
- **P2:** PS-3, PS-4, PS-6, TS-1, TS-3, TS-4, BS-1, BS-2, BS-4, SV-1, SV-2, SV-3, SV-4, SV-7, SO-1, SO-3
- **P3:** PS-5, TS-5, SV-6, EV-1, R7
- **Deferred:** PI-3, PI-6, BS-6

## Decisions

| Date | Ref | Decision |
| --- | --- | --- |
| 2026-12-17 | AC-DR-001 | The 52 findings are implemented by phase (P0 to P3), not as independent prompt edits. Shared contracts and deterministic state come before reasoning agents. |
| 2026-12-17 | AC-DR-001 §3.1 | Roadmap and Epic Strategist is a bounded reasoning agent. Context Keeper is a deterministic state reducer that records, retrieves, versions and compares state, and never infers intent, priority or approval. |
| 2026-12-17 | AC-DR-001 §3.2 | Prioritisation is conditional by level: objective (strategic alignment, expected outcome), epic or major feature (WSJF only with usable evidence), release scope (MoSCoW), story (parent priority, dependencies, release contribution), foundational work (risk reduction, opportunity enablement). Inputs labelled KNOWN, ASSUMED, UNKNOWN or NOT_APPLICABLE. Mostly UNKNOWN critical WSJF inputs return INSUFFICIENT_EVIDENCE_FOR_WSJF. |
| 2026-12-17 | AC-DR-001 §3.3 | **Supersedes universal foundation first.** A risk-based foundation gate blocks a story only when an unknown changes acceptance criteria, adds material security, compliance or data risk, affects several stories, could invalidate the solution, or prevents estimation or sequencing. Otherwise record the assumption and continue with a reversible slice. |
| 2026-12-17 | AC-DR-001 §3.4 | Versioned Context Brief: load in full at workflow start; between agents pass context id, version and delta; reload on version mismatch. No agent silently overwrites a recorded decision. |
| 2026-12-17 | AC-DR-001 §3.5 | `depends_on` and `unblocks` take `NONE`, `UNKNOWN` or item IDs. `UNKNOWN` blocks Ready when dependency knowledge is required; `NONE` does not. |
| 2026-12-17 | AC-DR-001 §3.6 | Verifier uses 7 hard gates plus quality indicators. A quality score cannot override a failed gate. |
| 2026-12-17 | AC-DR-001 §6 | Decision rights: agents recommend, the Product Owner decides, Backlog Operations executes, the Context Keeper records. No merge, delete, move or re-rank without PO approval. |
| 2026-12-17 | AC-DR-001 §8 | 15 deterministic system rules apply to all agents, including `NEEDS_CONTEXT` for missing required context. |
| 2026-12-17 | Thread | Focus is roadmap, epic and backlog management. Daily coordination, sprint planning and board handling are parked. |
| 2026-12-17 | P0 | Model-free checks (schemas, Ready rules, Context Keeper, file structure) count as the Eval for contract items. Items that change agent behaviour stay In progress until their model-run case (E19 to E22) passes. |
| 2026-12-18 | Step 2 | Scrum Operations is retired and replaced by Backlog Operations, which only executes approved changes through the five-step protocol. Its parked modes are kept, unloaded, in `agents/_parked/`. |
| 2026-12-17 | Thread | The 14-row UI checklist stays as the reference example for UI stories. |
| 2026-12-17 | Thread | ~~Foundation first on every new product~~ Superseded by AC-DR-001 §3.3. |

## Items by file

Columns: **Phase** and **Disposition** from AC-DR-001; **Contract**, **Eval** and **Evidence** are filled in when the item is implemented; **Commit** is the last commit that changed the item.

### New files and agents

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NEW-1 | No agent owns objectives, epics, roadmap or backlog order | Bounded Roadmap and Epic Strategist: recommends only; PO decides; Backlog Operations executes | P1 | Accepted with modification | In progress (v0.2 draft on branch; must be revised to AC-DR-001, see R8 to R12, and waits for P0) | | | | 209b37f |
| NEW-2 | The big picture is lost between handoffs | Context Keeper as a deterministic state reducer: records, retrieves, versions and compares a versioned Context Brief (id, version, delta). Never infers intent, priority or approval | P0 | Accepted with modification | Resolved | `contracts/CONTEXT_KEEPER.md`, `context_brief`/`context_delta` schemas, `tools/context_keeper.py` | CK01–CK11 pass | 37/37 contract evals pass on the Mac (Python 3.9) | c7b01bd |
| NEW-3 | Team specifics referenced but never defined | `TEAM_CONTEXT.md`, including the team Definition of Ready | P0 | Accepted | In progress (structure done; team values are UNKNOWN until Chandan fills them) | `project/TEAM_CONTEXT.md` | RS03 pass | Waiting on team values | c7b01bd |
| NEW-4 | New agents and files not registered | Register routing and instruction order in `AGENTS.md` | P1 | Accepted | In progress (Backlog Operations registered; Strategist registration pending) | AGENTS.md registry, routing and coordinator rows for Backlog Operations | RS05 pass | Strategist revision pending | BOCOMMIT |

### project/PROJECT_INSTRUCTIONS.md

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PI-1 | No contracts above story level | Canonical Objective, Epic, Feature, Story, Spike, Bug and ADR schemas | P0 | Accepted | Resolved | 7 item schemas + `common.schema.json`, `enums.json`, `tools/validate.py` | CT01–CT22 pass | 37/37 contract evals pass | c7b01bd |
| PI-2 | No prioritisation method | Conditional prioritisation by level with explicit evidence state | P1 | Accepted with modification | Open | | | |  |
| PI-3 | No Bug contract | Deferred: outside the roadmap, epic and backlog focus (Bug schema is still defined in PI-1) | Deferred | Deferred | Deferred | | | |  |
| PI-4 | No team specifics | Covered by NEW-3 | P0 | Accepted | In progress (covered by NEW-3) | `project/TEAM_CONTEXT.md` | RS03 pass | Waiting on team values | c7b01bd |
| PI-5 | Two copies of the story template | One canonical template, part of the PI-1 schemas | P0 | Accepted | Resolved | `contracts/templates/story.md` is the only layout; copies removed from PROJECT_INSTRUCTIONS and Product Story Author | CT02, RS01 pass | 37/37 contract evals pass | c7b01bd |
| PI-6 | `/scrum triage` missing from command list | Deferred: documentation hygiene | Deferred | Deferred | Deferred | | | |  |

### project/WORKING_PRINCIPLES.md and project/GUARDRAILS.md

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WP-1 | Every principle works at story level | "Pitch detail to the level": INVEST for stories only | P0 | Accepted | In progress (model eval E22 not yet run) | Working Principle 3 rewritten: pitch detail to the level | RS04, CT03 pass; E22 written | Model-run eval pending | c7b01bd |
| WP-2 | No prioritisation principle | Prioritise in the open: conditional method, labelled inputs, PO decides | P1 | Accepted with modification | Open | | | |  |
| WP-3 | No backlog health principle | "Keep the backlog useful": detail just in time, duplicates, age, size | P1 | Accepted | Open | | | |  |
| WP-4 | No roadmap shape | Horizons NOW, NEXT, LATER with explicit confidence; no dated promises | P1 | Accepted | Open | | | |  |
| WP-5 | No foundation-first principle | Risk-based foundation gate (AC-DR-001 §3.3): blocks only when an unknown changes acceptance criteria, adds material security, compliance or data risk, affects several stories, could invalidate the solution, or prevents estimation or sequencing. Otherwise record the assumption and continue with a reversible slice | P0 | Accepted with modification | Resolved | Working Principle 17; `foundation_unknown` in schemas; gate in `validate.py` | CT13–CT15, RS04 pass | 37/37 contract evals pass | c7b01bd |
| WP-6 | Guardrails weighted to build work | Approval and backlog-mutation guardrails; the 15 deterministic system rules (AC-DR-001 §8) | P0 | Accepted | In progress (model eval E21 not yet run) | GUARDRAILS: approval and backlog-mutation guardrails, 15 system rules; Keeper approval gate | CK03–CK05, CK07, CT21, RS04 pass; E21 written | Model-run eval pending | c7b01bd |

### agents/agile-coordinator/AGILE_COORDINATOR_AGENT.md

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AC-1 | No route for roadmap or epic work | Routing rows to the Strategist | P1 | Accepted | Open | | | |  |
| AC-2 | No "place in context" step | Bottom-up placement: request to problem to objective or epic to horizon | P1 | Accepted | Open | | | |  |
| AC-3 | One-way story pipeline | Top-down and bottom-up placement flows (four pipelines, AC-DR-001 §7) | P1 | Accepted | Open | | | |  |
| AC-4 | Output and handoff lack "where this fits" | Require parent objective, epic and problem; pass context id, version and delta | P1 | Accepted | Open | | | |  |
| AC-5 | Parked routes still live | Disable parked ceremony routes; reject or flag them as inactive | P0 | Accepted | In progress (model eval E19 not yet run) | Coordinator routes parked intents to `ROUTE_PARKED`; `NEEDS_CONTEXT` route added | RS02 pass; E19 written | Model-run eval pending | c7b01bd |
| AC-6 | Handoffs owned by the router | Coordinator routes only; Context Keeper owns context state, not handoff interpretation | P1 | Accepted with modification | Open | | | |  |

### agents/product-story-author/PRODUCT_STORY_AUTHOR_AGENT.md

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PS-1 | No "where it fits" section | Require objective, epic and problem context in every story | P1 | Accepted | Open | | | |  |
| PS-2 | Story level only | Take the epic from the Strategist as input | P1 | Accepted | Open | | | |  |
| PS-3 | No prioritisation inputs | Evidence and assumption labelling; story order from parent priority, dependencies and release contribution (no story scoring) | P2 | Accepted with modification | Open | | | |  |
| PS-4 | No foundational check | Apply the risk-based foundation gate (WP-5) | P2 | Accepted with modification | Open | | | |  |
| PS-5 | One detail level | Brief and refinement-ready authoring modes; 14-row UI checklist stays as the example | P3 | Accepted | Open | | | |  |
| PS-6 | No evidence for the problem | Evidence source with KNOWN, ASSUMED or UNKNOWN label | P2 | Accepted | Open | | | |  |

### agents/technical-story-author/TECHNICAL_STORY_AUTHOR_AGENT.md

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TS-1 | No Spike or ADR template | Spike and ADR templates (from the PI-1 schemas) | P2 | Accepted | Open | | | |  |
| TS-2 | Nothing says what an item unblocks | `depends_on` / `unblocks`: `NONE`, `UNKNOWN` or item IDs. `UNKNOWN` blocks Ready when dependency knowledge is required | P0 | Accepted with modification | Resolved | `dependency_list` in `common.schema.json`; Ready rule in `validate.py` | CT05–CT09 pass | 37/37 contract evals pass | c7b01bd |
| TS-3 | No foundation mode | `/tech foundation`, applying the risk-based gate | P2 | Accepted | Open | | | |  |
| TS-4 | No risk reduction and enablement input | Risk reduction and opportunity enablement for foundational work, labelled | P2 | Accepted with modification | Open | | | |  |
| TS-5 | File heavy to load (about 8 KB) | Load specialist checklists only when required | P3 | Accepted | Open | | | |  |
| TS-6 | Context limited to the parent outcome | Consume the versioned Context Brief | P1 | Accepted | Open | | | |  |

### agents/story-boundary-slicer/STORY_BOUNDARY_SLICING_AGENT.md

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BS-1 | No epic decomposition | `/scope epic`: story mapping and release lines | P2 | Accepted | Open | | | |  |
| BS-2 | Slices not prioritised | MoSCoW for release scope; no per-slice WSJF; "Won't (this increment)" with reason | P2 | Accepted with modification | Open | | | |  |
| BS-3 | Follow-ups have nowhere to go | Send to the Strategist as recommendations; Context Keeper records the observed delta | P1 | Accepted | Open | | | |  |
| BS-4 | No foundations slice | Foundations slice only when the risk-based gate triggers | P2 | Accepted with modification | Open | | | |  |
| BS-5 | Dependencies one-way | Shared `depends_on` / `unblocks` enums (TS-2) | P0 | Accepted with modification | Resolved | Shared `depends_on`/`unblocks` on every item; set check for unresolved dependencies | CT05–CT07, CT10 pass | 37/37 contract evals pass | c7b01bd |
| BS-6 | One-sprint rule has no sprint length | Deferred until sprint planning is active | Deferred | Deferred | Deferred | | | |  |

### agents/story-verifier/STORY_VERIFIER_AGENT.md

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SV-1 | No upward fit check | Check parent context and contribution to the outcome | P2 | Accepted | Open | | | |  |
| SV-2 | Single-story reviews only | `/verify epic` set-level review: coverage, gaps, duplicates, ordering | P2 | Accepted | Open | | | |  |
| SV-3 | No foundation-first check | Material foundational blockers (per the gate) fail Ready | P2 | Accepted with modification | Open | | | |  |
| SV-4 | Prioritisation inputs not checked | Check inputs carry KNOWN, ASSUMED, UNKNOWN or NOT_APPLICABLE | P2 | Accepted with modification | Open | | | |  |
| SV-5 | Ready has no standard | Ready gated on the team Definition of Ready (NEW-3) | P0 | Accepted | In progress (gates 1 to 6 enforced; gates 7 and 8 need team DoR and the P2 Verifier) | Definition of Ready in TEAM_CONTEXT; Ready rules in `validate.py` | CT08, CT10, CT11, CT13, CT22, RS03 pass | Waiting on team DoR | c7b01bd |
| SV-6 | Rubric under-weights fit | Replace the weighted score with 7 hard gates plus quality indicators; a score never overrides a failed gate (AC-DR-001 §3.6) | P3 | Accepted with modification | Open | | | |  |
| SV-7 | Follow-up findings have no destination | Send follow-up and release-level findings to the Strategist | P2 | Accepted | Open | | | |  |

### agents/scrum-operations/SCRUM_OPERATIONS_AGENT.md (moved to agents/_parked/SCRUM_OPERATIONS_PARKED.md)

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SO-1 | No backlog health check | Backlog-health detection: orphans, duplicates, missing MoSCoW, ageing, over-detailed low items | P2 | Accepted | Open | | | |  |
| SO-2 | Parked content loaded every time | Disable parked ceremony routes and content | P0 | Accepted | Resolved | Parked modes moved to `agents/_parked/` (never loaded); AGENTS.md forbids loading it | RS02, RS05 pass | 50/50 contract evals pass | BOCOMMIT |
| SO-3 | Useful parts in the wrong agent | Split analysis from execution: Strategist analyses; Backlog Operations executes approved changes | P2 | Accepted with modification | In progress (execution side done; Strategist analysis side comes with the Strategist revision) | Backlog Operations executes only; analysis assigned to the Strategist | BO03 pass | Strategist revision pending | BOCOMMIT |
| SO-4 | Backlog changes have no protocol | Five-step backlog-change protocol for every mutation, with audit record | P1 | Accepted | Resolved | `backlog_change.schema.json`, `tools/backlog_change.py`, five-step protocol in `agents/backlog-operations/` | BO01–BO12 pass; E21, E23 written | 50/50 contract evals pass on the Mac | BOCOMMIT |

### evaluations/

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EV-1 | No cases for the new behaviour | Six suites: routing, traceability, context integrity, foundation gating, decision authority, epic coherence; targets in AC-DR-001 §9.7; includes RS01 to RS08 | P3 | Accepted | Open | | | |  |

### agents/roadmap-epic-strategist/ (review of v0.1 and alignment with AC-DR-001)

| ID | Gap | Settled fix | Phase | Disposition | Status | Contract | Eval | Evidence | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | Six modes in one prompt; about 13.7 KB | Launch with place, epic, foundation, prioritise; move templates to a file | P1 | Review finding | Open | | | |  |
| R2 | WSJF numbers look more exact than they are | Conditional prioritisation, evidence labels, INSUFFICIENT_EVIDENCE_FOR_WSJF | P1 | Review finding | In progress (contract updated in v0.2; evaluation pending) | | | | 209b37f |
| R3 | Quality capped by backlog context | Define input format; work on a filtered slice; NEEDS_CONTEXT when missing | P1 | Review finding | Open | | | |  |
| R4 | No duty to challenge | "Challenge" field in every output | P1 | Review finding | Open | | | |  |
| R5 | Decisions can be re-argued | Read the Context Keeper's recorded decisions; never silently overwrite one | P1 | Review finding | Open | | | |  |
| R6 | Outcome measures can be weak | Require a leading indicator with baseline or UNKNOWN | P1 | Review finding | Open | | | |  |
| R7 | No evals | RS01 to RS08 written in the review file; merge into `cases.jsonl` under EV-1 | P3 | Review finding | In progress (cases written; not yet in cases.jsonl or run) | | | | 209b37f |
| R8 | v0.2 applies a universal foundation-first rule ("feature epics stay out of Now while a foundational question is open") | Replace with the risk-based foundation gate (WP-5) | P1 | Conflict with AC-DR-001 | Open | | | |  |
| R9 | v0.2 uses free-text dependencies | Use `depends_on` / `unblocks` enums: `NONE`, `UNKNOWN` or IDs | P1 | Conflict with AC-DR-001 | Open | | | |  |
| R10 | v0.2 says "not verified" when context is missing | Return the `NEEDS_CONTEXT` failure state | P1 | Conflict with AC-DR-001 | Open | | | |  |
| R11 | v0.2 sends changes to Scrum Operations and the Context Keeper as owner of handoffs | Follow the decision-rights table (AC-DR-001 §6): Strategist recommends, PO decides, Backlog Operations executes, Context Keeper records proposed deltas | P1 | Conflict with AC-DR-001 | Open | | | |  |
| R12 | v0.2 has free-form outputs | Fixed output contracts, enums and failure states (rule 15); horizons NOW, NEXT, LATER | P1 | Conflict with AC-DR-001 | Open | | | |  |

## Change log by file

Newest first in each file. One row per commit that touches the file.

### AGENTS.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 1.2 | Registry and routing point to Backlog Operations; never load agents/_parked/ | NEW-4, SO-2 | BOCOMMIT |
| 2026-12-17 | 1.1 | Instruction order adds TEAM_CONTEXT, contracts and the Context Brief envelope; parked routes return ROUTE_PARKED; contracts are the source of truth | NEW-3, AC-5, SO-2, PI-1 | c7b01bd |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### project/PROJECT_INSTRUCTIONS.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 1.2 | `/backlog propose`, `/backlog apply`, `/backlog report` replace `/scrum update` | SO-4 | BOCOMMIT |
| 2026-12-17 | 1.1 | Active versus parked work; contracts and team context section; story layout replaced by pointer to the canonical contract; parked commands marked | PI-1, PI-4, PI-5, AC-5 | c7b01bd |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### project/WORKING_PRINCIPLES.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.1 | Principle 2 mapped to evidence labels; principle 3 becomes pitch detail to the level; new principle 17 risk-based foundation gate | WP-1, WP-5 | c7b01bd |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### project/GUARDRAILS.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 1.2 | Handoff guardrail names Backlog Operations and per-operation reporting | SO-4 | BOCOMMIT |
| 2026-12-17 | 1.1 | Approval and backlog-mutation guardrails; the 15 deterministic system rules | WP-6 | c7b01bd |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/agile-coordinator/AGILE_COORDINATOR_AGENT.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 1.2 | Backlog changes route to Backlog Operations | NEW-4 | BOCOMMIT |
| 2026-12-17 | 1.1 | Parked intents return ROUTE_PARKED; missing context returns NEEDS_CONTEXT; board mutation renamed approved backlog change | AC-5 | c7b01bd |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/product-story-author/PRODUCT_STORY_AUTHOR_AGENT.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 1.2 | Approved versions go to Backlog Operations | SO-3 | BOCOMMIT |
| 2026-12-17 | 1.1 | Duplicate story layout removed; points to the canonical contract and template | PI-5 | c7b01bd |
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
| 2026-12-18 | 1.1 | Approved versions go to Backlog Operations | SO-3 | BOCOMMIT |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### agents/scrum-operations/SCRUM_OPERATIONS_AGENT.md (moved to agents/_parked/SCRUM_OPERATIONS_PARKED.md)
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | parked | Moved out of the loaded agents; header says do not load | SO-2 | BOCOMMIT |
| 2026-12-17 | 1.1 | Parked-modes banner; only update mode active | SO-2 | c7b01bd |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### contracts/ (new)
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 1.1 | Backlog Change schema and `backlog_change.py`; Context Keeper `RECORD_CHANGE`; new failure states STALE_STATE and CHANGE_BREAKS_CONTRACT | SO-4 | BOCOMMIT |
| 2026-12-17 | 1.0 | Canonical schemas, enums, story template, Context Keeper spec and tools | NEW-2, PI-1, PI-5, TS-2, BS-5, WP-5 | c7b01bd |

### project/TEAM_CONTEXT.md (new)
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 0.1 | Team context skeleton with Definition of Ready; team values UNKNOWN | NEW-3, PI-4, SV-5 | c7b01bd |

### evaluations/contracts/ (new)
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 1.1 | BO01–BO12 and RS05 added; 50 cases | SO-2, SO-4 | BOCOMMIT |
| 2026-12-17 | 1.0 | 37 model-free cases (CT, CK, RS) and runner | NEW-2, PI-1, PI-5, TS-2, BS-5, WP-5, WP-6, SV-5, AC-5, SO-2 | c7b01bd |

### agents/backlog-operations/BACKLOG_OPERATIONS_AGENT.md (new)
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 1.0 | New agent: executes approved changes only, five-step protocol, operations table, output contract | SO-3, SO-4 | BOCOMMIT |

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
| 2026-12-18 | 1.2 | E23 stale state; BO cases described | SO-4 | BOCOMMIT |
| 2026-12-17 | 1.1 | Cases E19 to E22; section on deterministic contract evaluations | AC-5, SO-2, PI-1, PI-5, WP-1, WP-6 | c7b01bd |
| 2026-12-17 | 1.0 | Baseline | | a4f4acc |

### evaluations/cases.jsonl
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 1.2 | E21 moved to Backlog Operations; E14 parked; E23 added | SO-4, WP-6 | BOCOMMIT |
| 2026-12-17 | 1.1 | E01 and E17 marked parked; E19 to E22 added | AC-5, SO-2, PI-1, PI-5, WP-1, WP-6 | c7b01bd |
| 2026-12-17 | 1.0 | Baseline (E01 to E18) | | a4f4acc |

### review/AC-DR-001_review_verdict_and_settlement.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-17 | 1.0 | Decision record added: verdict, settlement, phases, decision rights, system rules, evaluation targets | All | 3cff054 |

### review/REVIEW_TRACKER.md
| Date | Version | Change | Items | Commit |
| --- | --- | --- | --- | --- |
| 2026-12-18 | 2.2 | Step 2 applied: SO-2 and SO-4 Resolved; SO-3 and NEW-4 In progress | SO-2, SO-3, SO-4, NEW-4 | BOCOMMIT |
| 2026-12-17 | 2.1 | P0 applied: 6 items Resolved, 7 In progress with contract and eval evidence | P0 | c7b01bd |
| 2026-12-17 | 2.0 | Applied AC-DR-001: phases, dispositions, settled fixes, resolution rule (Contract, Eval, Evidence), R2 and R7 moved back to In progress, PI-3, PI-6 and BS-6 deferred, R8 to R12 added for Strategist conflicts, foundation-first decision superseded | All | 3cff054 |
| 2026-12-17 | 1.0 | Tracker created from the alignment review | All | f4de89f |
