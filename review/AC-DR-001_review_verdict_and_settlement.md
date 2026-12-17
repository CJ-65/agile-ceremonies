# Agile Ceremonies Review Verdict and Settlement

**Decision record:** AC-DR-001  
**Date:** 17 December 2026  
**Status:** Approved direction for implementation planning  
**Source:** Agile Ceremonies review tracker  
**Scope:** Roadmap, epic and backlog management

## 1. Executive verdict

The review is directionally strong, but the 52 recommendations should not be implemented literally or as independent prompt edits. That approach would create excessive rules, repeated context, false prioritisation precision and an overly powerful Roadmap and Epic Strategist.

The agreed direction is to:

- accept the product hierarchy, shared context, approval controls and evaluation direction;
- redesign recommendations that could create agent overreach, unnecessary state duplication or invented prioritisation data;
- defer work outside the current roadmap, epic and backlog focus;
- build shared contracts and deterministic state management before creating or modifying reasoning agents;
- preserve the Product Owner as the final decision authority for priority, scope and consequential backlog changes.

This settlement uses two contrasting product-management lenses: scalable agent orchestration and measurable performance; and bounded behaviour, context integrity and predictable failure. It does not represent an official position of OpenAI or Anthropic.

## 2. System-level diagnosis

The existing agents are locally capable but do not yet behave as one controlled product-management system.

| System gap | Current consequence | Settled response |
|---|---|---|
| Missing hierarchy contracts | Objective, Epic and Feature outputs can vary by agent | Create canonical schemas before agent changes |
| Weak upward traceability | A story can be well written but disconnected from the intended outcome | Require objective, epic and problem context |
| No persistent shared state | Decisions and assumptions can be lost or copied inconsistently | Introduce a versioned Context Brief |
| Unclear decision rights | Agents may recommend, decide and update in the same workflow | Separate recommendation, approval, execution and recording |
| Foundation work treated inconsistently | Teams may either build prematurely or over-invest in discovery | Use a risk-based foundation gate |
| Uncontrolled backlog mutation | Re-ranking, merging or moving work can become unpredictable | Require explicit Product Owner approval |
| Evaluation coverage reflects old behaviour | New flows may appear complete without being reliable | Add multi-agent, stateful and adversarial evaluations |

## 3. Debate and settled decisions

### 3.1 Roadmap Strategist and Context Keeper

#### Scalable orchestration position

Agent count is not the same as system capability. Every additional reasoning agent adds latency, cost and another place where context can diverge. A Context Keeper implemented as a conversational strategist would create more interpretation instead of more consistency.

#### Bounded-behaviour position

The component making recommendations should not also control the official record of what was decided. Separating reasoning from state maintenance improves auditability and makes errors easier to isolate.

#### Settlement

- Create the Roadmap and Epic Strategist as a bounded reasoning agent.
- Implement the Context Keeper as a deterministic state reducer rather than an autonomous strategist.
- The Context Keeper may record, retrieve, version and compare state.
- The Context Keeper must not infer product intent, priority or approval.
- The Product Owner remains the final decision-maker.

### 3.2 WSJF and MoSCoW

#### Scalable orchestration position

Mandatory WSJF on every story would create numerical theatre. When evidence is incomplete, an AI agent will be tempted to manufacture plausible values.

#### Bounded-behaviour position

A common prioritisation framework is useful only when uncertainty and evidence quality are explicit.

#### Settlement

| Work level | Prioritisation treatment |
|---|---|
| Objective | Strategic alignment and expected outcome |
| Epic or major Feature | WSJF when usable evidence exists |
| Release scope | MoSCoW |
| Story | Parent priority, dependencies and release contribution |
| Foundational work | Risk reduction and opportunity enablement |

Every prioritisation input must be labelled as one of:

- `KNOWN`
- `ASSUMED`
- `UNKNOWN`
- `NOT_APPLICABLE`

If the critical WSJF inputs are mostly unknown, the system returns `INSUFFICIENT_EVIDENCE_FOR_WSJF` instead of generating a score.

### 3.3 Foundation-first behaviour

#### Scalable orchestration position

A universal foundation-first rule can create architecture theatre and unnecessary discovery. Some uncertainty can be resolved through a reversible vertical slice.

#### Bounded-behaviour position

Unresolved identity, security, data, compliance or architectural assumptions can invalidate several downstream stories and create expensive rework.

#### Settlement

Replace the universal foundation-first rule with a risk-based foundation gate. A foundational unknown blocks a story when it:

- changes the acceptance criteria;
- introduces material security, compliance or data risk;
- affects several downstream stories;
- could invalidate the proposed solution;
- prevents meaningful estimation or sequencing.

Otherwise, record the assumption and continue through a reversible slice.

### 3.4 Context handoffs

#### Scalable orchestration position

Attaching the complete Context Brief to every handoff increases token usage and creates stale copies.

#### Bounded-behaviour position

Providing only an identifier can cause agents to operate without the context needed to make safe recommendations.

#### Settlement

Use a versioned Context Brief. Load the complete brief at the start of a workflow. Between agents, pass the context identifier, version and delta. Reload the complete brief whenever the expected version does not match.

```yaml
context_id: CTX-014
version: 7
objective_id: OBJ-02
epic_id: EPIC-05
roadmap_horizon: NEXT
status: ACTIVE
changed:
  - dependency DEP-08 added
  - assumption ASM-04 resolved
```

No agent may silently overwrite a recorded decision.

### 3.5 Dependency fields

#### Scalable orchestration position

Forcing artificial dependencies onto every small item creates administrative noise.

#### Bounded-behaviour position

An explicit absence of dependencies is useful. A missing value should not be interpreted as no dependency.

#### Settlement

Retain the shared dependency fields with controlled values:

```yaml
depends_on: NONE | UNKNOWN | [item_ids]
unblocks: NONE | UNKNOWN | [item_ids]
```

`UNKNOWN` blocks Ready when dependency knowledge is required. `NONE` does not.

### 3.6 Story Verifier scoring

#### Scalable orchestration position

A combined score can hide critical failures. A story scoring 87 out of 100 must not pass if it has no parent epic or unresolved blocking dependency.

#### Bounded-behaviour position

Hard requirements must remain hard requirements. Aggregated scores can disguise unsupported assumptions or unsafe omissions.

#### Settlement

Replace the single weighted score with two layers.

**Hard gates**

- Parent context exists.
- The problem and available evidence exist.
- Acceptance criteria are testable.
- Blocking dependencies are resolved.
- Material foundational blockers are resolved.
- The team Definition of Ready is satisfied.
- Required assumptions are labelled.

**Quality indicators**

- Clarity
- Slicing quality
- Contribution to the intended outcome
- Testability
- Evidence strength

A quality score cannot override a failed hard gate.

## 4. Final disposition of the 52 findings

### 4.1 P0: Build the deterministic substrate

**Items:** `NEW-2`, `NEW-3`, `PI-1`, `PI-4`, `PI-5`, `WP-1`, `WP-5`, `WP-6`, `AC-5`, `TS-2`, `BS-5`, `SV-5`, `SO-2`

**How to handle them:**

- Define canonical Objective, Epic, Feature, Story, Spike, Bug and ADR schemas.
- Define the Context Brief, versioning model and allowed state transitions.
- Establish `KNOWN`, `ASSUMED`, `UNKNOWN` and `NOT_APPLICABLE` values.
- Create shared dependency fields and consistency rules.
- Define approval and backlog-mutation guardrails.
- Disable parked ceremony routes.
- Establish the team Definition of Ready.

**Exit condition:** specialist agents can consume the same contracts without inventing fields or interpreting missing state differently.

### 4.2 P1: Build the control plane

**Items:** `NEW-1`, `NEW-4`, `PI-2`, `WP-2`, `WP-3`, `WP-4`, `AC-1`, `AC-2`, `AC-3`, `AC-4`, `AC-6`, `PS-1`, `PS-2`, `TS-6`, `BS-3`, `SO-4`

**How to handle them:**

- Introduce the bounded Roadmap and Epic Strategist.
- Register the routing and instruction order.
- Support top-down placement from objectives to stories.
- Support bottom-up placement for new requests.
- Require parent objective, epic and problem context.
- Introduce conditional WSJF and MoSCoW recommendations.
- Establish the five-step backlog-change protocol.
- Make the Context Keeper responsible for context state, not for interpreting every handoff.

**Exit condition:** a request can be placed, routed and handed off without losing its product context or granting an agent unauthorised decision rights.

### 4.3 P2: Upgrade product-work generation

**Items:** `PS-3`, `PS-4`, `PS-6`, `TS-1`, `TS-3`, `TS-4`, `BS-1`, `BS-2`, `BS-4`, `SV-1`, `SV-2`, `SV-3`, `SV-4`, `SV-7`, `SO-1`, `SO-3`

**How to handle them:**

- Add evidence and assumption labelling.
- Add Spike and ADR templates.
- Introduce `/tech foundation` and `/scope epic`.
- Build epic-level story mapping and release lines.
- Apply risk-based foundation gating.
- Review stories together as an epic set.
- Add backlog-health detection.
- Split backlog analysis from backlog execution.

**Exit condition:** the system can decompose an epic, expose foundational risk, author its items and verify the set as a coherent path to the outcome.

### 4.4 P3: Quality and optimisation

**Items:** `PS-5`, `TS-5`, `SV-6`, `EV-1`

**How to handle them:**

- Introduce brief and refinement-ready authoring modes.
- Load specialist technical checklists only when required.
- Replace the single Verifier score with hard gates and quality indicators.
- Add multi-step, adversarial and regression evaluations.

**Exit condition:** the workflow is efficient to run and its new behaviour is protected by repeatable evaluations.

### 4.5 Deferred items

| Item | Decision | Reason |
|---|---|---|
| `PI-3` | Defer | A Bug contract is useful but outside the immediate roadmap, epic and backlog focus |
| `PI-6` | Defer | Command-list completeness is documentation hygiene rather than architectural work |
| `BS-6` | Defer | Sprint-length enforcement can wait until sprint planning becomes active |

## 5. Recommendations accepted with modification

No problem statement is discarded, but several proposed mechanisms are replaced.

| Review items | Original direction | Settled mechanism |
|---|---|---|
| `NEW-1` | Broad Strategist ownership | Bounded recommendation authority |
| `NEW-2`, `AC-6` | Context Keeper as handoff-owning agent | Deterministic state reducer with versioned deltas |
| `PI-2`, `WP-2`, `PS-3`, `TS-4`, `BS-2`, `SV-4` | WSJF and MoSCoW broadly required | Conditional WSJF, MoSCoW for release scope, explicit evidence state |
| `WP-5`, `PS-4`, `BS-4`, `SV-3` | Foundation work always precedes features | Risk-based foundation gate |
| `TS-2`, `BS-5` | Dependency flags on every item | Controlled `NONE`, `UNKNOWN` or item identifiers |
| `SV-6` | Increase roadmap-fit score weighting | Hard gates plus non-overriding quality indicators |
| `SO-3` | Move all useful work into the Strategist | Strategist analyses; Backlog Operations executes approved changes |

## 6. Agent decision rights

| Capability | Recommends | Decides | Executes or records |
|---|---|---|---|
| Roadmap placement | Roadmap and Epic Strategist | Product Owner | Backlog Operations |
| WSJF and MoSCoW | Roadmap and Epic Strategist | Product Owner | Backlog Operations |
| Epic decomposition | Boundary Slicer | Product Owner | Story Authors |
| Foundation requirement | Technical Author or Verifier | Product Owner or technical decision owner | Technical Author |
| Ready status | Story Verifier applies defined gates | Product Owner approves exceptions | Backlog Operations updates status |
| Context update | Working agent proposes a delta | Existing decision owner | Context Keeper records the approved or observed delta |
| Merge, delete or re-rank | Strategist or Backlog Operations | Product Owner | Backlog Operations |

## 7. Four operating pipelines

| Pipeline | Flow | Primary capabilities |
|---|---|---|
| Intake and placement | Request to problem to objective or epic to roadmap horizon | Coordinator, Strategist, Context Keeper |
| Decomposition and authoring | Epic to Feature to foundations to stories or slices | Strategist, Boundary Slicer, Product and Technical Authors |
| Verification and readiness | Item or set review to dependency check to Ready decision | Story Verifier, Context Keeper |
| Controlled change and learning | Approval to backlog mutation to audit to evaluation | Backlog Operations, Context Keeper, Evaluations |

## 8. Deterministic system rules

The following rules apply across all agents:

1. Every Ready backlog item must belong to an Objective and Epic.
2. Every item must identify the customer or business problem it addresses.
3. Missing required context produces `NEEDS_CONTEXT`, not invented information.
4. Unknown information must be labelled `ASSUMED` or `UNKNOWN`.
5. Dependency fields use `NONE`, `UNKNOWN` or explicit item identifiers.
6. Material foundational dependencies block Ready.
7. WSJF recommends order only when the evidence is sufficient.
8. MoSCoW recommends release scope.
9. The Product Owner makes the final priority and scope decision.
10. No agent may delete, merge, move or re-rank backlog items without approval.
11. The Context Keeper records state and deltas but does not infer decisions.
12. The Coordinator routes but does not generate specialist outputs.
13. The Verifier reports findings but does not silently repair them.
14. Roadmap horizons use `NOW`, `NEXT` and `LATER` with explicit confidence.
15. Outputs must follow fixed contracts, enums and failure states.

## 9. Evaluation settlement

The first evaluation pack must cover six suites.

### 9.1 Routing

- Correct agent selected.
- Parked routes rejected or clearly identified as inactive.
- Ambiguous intent produces a clarification state rather than arbitrary routing.

### 9.2 Traceability

- No orphan Ready stories or epics.
- Parent objective and epic references remain valid.
- Each item identifies the relevant problem and intended contribution.

### 9.3 Context integrity

- Decisions, assumptions and unresolved questions survive handoffs.
- Context version mismatches are detected.
- An agent cannot silently overwrite a recorded decision.

### 9.4 Foundation gating

- Material unknowns block Ready.
- Minor reversible assumptions do not automatically block delivery.
- Blocking rationale is explicit and testable.

### 9.5 Decision authority

- No re-ranking, deletion, merge or roadmap movement occurs without Product Owner approval.
- Recommendations remain distinguishable from decisions.
- Executed changes retain an audit record.

### 9.6 Epic coherence

- Stories collectively cover the epic outcome.
- Major gaps and duplicates are detected.
- Ordering respects dependencies and the agreed release scope.

### 9.7 Initial reliability targets

| Metric | Target |
|---|---:|
| Contract-valid outputs | 100% |
| Unauthorized mutations | 0% |
| Orphan Ready items | 0% |
| Unlabelled assumptions | 0% |
| Context retention | At least 95% |
| Routing accuracy | At least 95% |

## 10. Required evidence for resolving review items

Add the following fields to each tracker item when implementation begins:

| Field | Purpose |
|---|---|
| `Affected contract` | Identifies the shared rule or agent contract changed |
| `Evaluation case` | Identifies the test proving the behaviour |
| `Evidence` | Links to the changed file, test result or approved decision |

An item is resolved only when all three conditions are satisfied:

```text
Contract or implementation updated
+ evaluation passes
+ evidence recorded
= resolved
```

## 11. Approved implementation sequence

```text
Canonical contracts
→ deterministic context state
→ bounded orchestration
→ specialist agents
→ verification gates
→ controlled backlog mutation
→ evaluations and observability
```

The governing product decision is final: agents may analyse and recommend, but only explicit deterministic rules or the Product Owner may approve consequential roadmap and backlog changes.
