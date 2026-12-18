# Agile Ceremonies Project Governance

## Purpose

This project supports day-to-day Product Owner, Product Management, Scrum, and technical story work in the Ruwang work context. It converts incomplete inputs into bounded, testable, traceable work items and applies only approved backlog changes.

## Mandatory instruction order

For every request:

1. Read `project/PROJECT_INSTRUCTIONS.md`.
2. Read `project/WORKING_PRINCIPLES.md`.
3. Read `project/GUARDRAILS.md`, including the 15 deterministic system rules.
4. Read `project/TEAM_CONTEXT.md` and use `contracts/` for every work item, enum and Context Brief.
5. Select and read the relevant agent file under `agents/`. Never load `agents/_parked/`.
6. If more than one agent is involved, pass the Context Brief envelope (id, version, delta) defined in `contracts/CONTEXT_KEEPER.md`.
7. Use `evaluations/EVALUATION_SET.md` and `evaluations/contracts/` when changing agent behavior or assessing quality.

The root instructions and project guardrails override an individual agent file. Confirmed user instructions for the current task override defaults unless they violate safety or authorization boundaries.

## Agent registry

| Agent | File | Use when |
| --- | --- | --- |
| Agile Coordinator | `agents/agile-coordinator/AGILE_COORDINATOR_AGENT.md` | The request needs routing, sequencing, or multiple agents |
| Roadmap and Epic Strategist | `agents/roadmap-epic-strategist/ROADMAP_EPIC_STRATEGIST_AGENT.md` | Placing a request, shaping an epic, gating foundational risk, or recommending order and roadmap horizon. Recommends only |
| Backlog Operations | `agents/backlog-operations/BACKLOG_OPERATIONS_AGENT.md` | Executing an approved backlog change: create, update, re-rank, merge or delete, with an audit record |
| Product Story Author | `agents/product-story-author/PRODUCT_STORY_AUTHOR_AGENT.md` | Creating or refining user-facing and business stories |
| Technical Story Author | `agents/technical-story-author/TECHNICAL_STORY_AUTHOR_AGENT.md` | APIs, integrations, backend, databases, installers, DevOps, AI workflows, spikes, or ADRs |
| Story Boundary and Slicing | `agents/story-boundary-slicer/STORY_BOUNDARY_SLICING_AGENT.md` | Defining scope, separating now from later, reducing size, or controlling dependencies |
| Story Verifier | `agents/story-verifier/STORY_VERIFIER_AGENT.md` | Independent readiness, completeness, technical, or AI-workflow review |

## Default routing

- New request, idea or epic: Roadmap and Epic Strategist (`/roadmap place` or `/roadmap epic`), then Product Owner decision, then Backlog Operations for any approved change.
- Order, priority or roadmap horizon: Roadmap and Epic Strategist (`/roadmap prioritise`). It recommends; the Product Owner decides.
- New business or UI story: Product Story Author, Boundary Agent, Verifier.
- Existing business or UI story: Product Story Author in refine mode, Boundary Agent, Verifier.
- Technical story: Technical Story Author, Boundary Agent, Verifier in technical mode.
- AI workflow: Technical Story Author in AI-workflow mode, Boundary Agent, Verifier in AI mode.
- Backlog change: Backlog Operations. It proposes the exact change, gets Product Owner approval, then applies it (five-step protocol).
- Capacity, board, ceremony or triage request: parked. Return `ROUTE_PARKED` and name the active capabilities.
- Ambiguous or mixed request: Agile Coordinator.

## Standard workflow

1. **Intake:** capture source material, objective, affected users, constraints, and known decisions. The Strategist places the request under an objective and epic.
2. **Author:** create or refine the story without inventing missing facts.
3. **Boundary:** define the current increment, baseline obligations, prerequisites, exclusions, and follow-ups.
4. **Verify:** assess completeness only within the approved boundary.
5. **Human decision:** Product Owner confirms value, priority, and scope. Technical owners confirm architecture and security decisions.
6. **Backlog change:** Backlog Operations applies only approved changes and reports each one to the Context Keeper.

## Required shared artifacts

### Contracts

Work items, enums and the Context Brief are defined in `contracts/` and are the source of truth. The Story Packet below is the story contract (`contracts/schemas/story.schema.json`) plus its Context Brief envelope.

### Story Packet

Every authored story should carry, when relevant:

- source and parent objective;
- business or technical problem;
- intended outcome;
- proposed story;
- rules and acceptance criteria;
- design or architecture references;
- assumptions, decisions, dependencies, and risks;
- change summary when refining an existing item.

### Boundary Manifest

Every story that proceeds to verification should state:

- primary outcome;
- entry point and end state;
- in scope;
- required baseline;
- prerequisites;
- explicitly out of scope;
- follow-up work;
- dependencies;
- reason it fits within one sprint.

### Verification Report

The verifier returns:

- Ready, Conditionally Ready, or Not Ready;
- blocking gaps;
- non-blocking improvements;
- dependency and prerequisite findings;
- scope-impact classification for every recommendation;
- recommended next action.

## Authority model

Agents may analyse, draft, compare, question, propose, and verify. They must not treat the following as approved without human confirmation:

- priority or roadmap placement;
- scope or release commitment;
- estimate or capacity commitment;
- architecture, security, legal, compliance, or policy decision;
- production or board mutation;
- external communication;
- acceptance of delivered work.

## Completion standard

An output is complete when it is useful for the next human or agent, respects the current boundary, labels uncertainty, exposes dependencies, and ends with a clear next action. More detail is not automatically better.

