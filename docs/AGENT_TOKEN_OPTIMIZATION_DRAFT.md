# Agent Token Optimization Strategy

**Status:** DRAFT  
**Version:** 0.1  
**Date:** 18 December 2026  
**Project:** Agile Ceremonies  
**Scope:** Quality-preserving token optimization for the multi-agent product-management workflow

## 1. Purpose

This document defines how the Agile Ceremonies agents should reduce token usage without degrading task handling, reasoning quality, traceability, decision controls or output reliability.

The optimization target is not the smallest prompt or the fewest tokens per request. The target is:

> Fewer tokens per accepted, correct outcome, without increasing retries, rework or missed context.

A shorter prompt that produces an incomplete result or requires another run is not an optimization.

## 2. Quality-preservation oracle

An optimized workflow must preserve the following semantics:

- Objective, Epic and customer-problem traceability
- Decisions, assumptions and open questions
- Dependency and foundational-blocker detection
- Definition of Ready enforcement
- Acceptance-criteria quality
- Product Owner approval boundaries
- Evidence and source linkage
- Output-contract compliance
- Correct handling of `KNOWN`, `ASSUMED`, `UNKNOWN` and `NOT_APPLICABLE`

These fields must not be removed merely to save tokens.

## 3. Optimization principle

Measure tokens for the completed task rather than one model call.

```text
Total task tokens =
tool and schema discovery
+ shared instructions
+ agent instructions
+ task context
+ retrieved references
+ output
+ retries
+ handoffs
```

The primary efficiency metric is `tokens_per_accepted_outcome`.

Supporting measures include:

- retries per task;
- human rework required;
- contract-valid output rate;
- context-retention rate;
- unauthorized mutation rate;
- elapsed time per accepted outcome.

## 4. Target context architecture

Each agent should receive four context layers.

| Layer | Contents | Loading rule |
|---|---|---|
| Core rules | Decision rights, hard guardrails and shared states | Always loaded |
| Agent card | One role, supported modes and output contract | Only for the selected agent |
| Task envelope | Target item, problem, parent, constraints and required output | Every task |
| References | Templates, examples and specialist checklists | Loaded only when triggered |

This design prevents every agent from receiving every rule, template and example.

## 5. Compact task envelope

The task envelope replaces full conversation history and repeated project explanations.

```yaml
task_id: TASK-104
mode: verify_story

target:
  type: story
  id: STORY-218

context:
  context_id: CTX-014
  version: 7
  objective_id: OBJ-02
  epic_id: EPIC-05
  problem: Reduce onboarding abandonment
  roadmap_horizon: NEXT

state:
  decisions: [DEC-03]
  assumptions: [ASM-04]
  depends_on: [SPIKE-11]
  unblocks: [STORY-221]

authority:
  may_recommend: true
  may_mutate: false
  approval_owner: Product Owner

output_contract: story_verification_v1
```

The task envelope must contain only facts needed for the selected operation. References remain retrievable through stable identifiers.

## 6. Context handoff strategy

### 6.1 Full context

Load the complete Context Brief when:

- a workflow begins;
- the context version does not match;
- the task crosses an Objective or Epic boundary;
- the agent identifies a material contradiction;
- the requested mode is `deep`.

### 6.2 Delta context

Between agents, pass:

- context identifier;
- expected version;
- changed decisions;
- resolved or new assumptions;
- changed dependencies;
- new open questions.

The Context Keeper records and versions the delta. It does not reinterpret product intent.

## 7. Agent-specific optimization

| Agent | Always provide | Load only when required |
|---|---|---|
| Agile Coordinator | Routing rules, active registry and task intent | Specialist instructions, templates and complete Context Brief |
| Context Keeper | Current context version, proposed delta and allowed fields | Conversation history and specialist reasoning |
| Roadmap and Epic Strategist | Objective, problem, relevant epics and candidate items | Complete backlog and full story bodies |
| Product Story Author | Parent context, evidence, constraints and selected template | Technical checklists and UI checklist for non-UI stories |
| Technical Story Author | Technical context, constraints and selected mode | OAuth, API, installer and DevOps references unless triggered |
| Story Boundary Slicer | Epic outcome, constraints, dependencies and release objective | Unrelated roadmap items and completed stories |
| Story Verifier | Target artifact, parent summary, DoR and verification contract | Full conversation and unrelated backlog items |
| Backlog Operations | Approved action, target identifiers and expected state | Product-strategy narrative and complete backlog export |

## 8. Adaptive execution modes

### 8.1 Brief

Use for:

- initial backlog capture;
- routing;
- state updates;
- straightforward approved mutations.

Produce the minimum contract-valid result.

### 8.2 Standard

Use for:

- normal story authoring;
- routine verification;
- simple slicing;
- contained technical work.

Load the parent context and only the relevant templates or references.

### 8.3 Deep

Use for:

- Epic decomposition;
- roadmap decisions involving several Epics;
- cross-cutting technical work;
- high-risk foundation decisions;
- unresolved context contradictions.

Deep mode expands context deliberately. It must not be the default.

### 8.4 Escalation triggers

Escalate from Brief or Standard when:

- several Epics are involved;
- more than ten related items must be compared;
- a cross-cutting dependency exists;
- security, compliance, identity or data architecture is affected;
- the initial result is `NEEDS_MORE_CONTEXT`;
- the user explicitly requests deep analysis.

## 9. Information that must not be compressed

Never summarize away:

- approved decisions;
- unresolved assumptions;
- customer or business problem;
- acceptance criteria;
- material dependencies;
- foundational blockers;
- prioritisation evidence;
- approval status;
- reasons for blocking Ready.

Safe candidates for reduction include:

- repeated Agile explanations;
- duplicated templates;
- generic examples;
- parked instructions;
- unchanged artifact content;
- full conversation transcripts;
- checklists unrelated to the selected mode;
- previous outputs available through a stable reference.

## 10. Optimization backlog

| ID | Priority | Change | Evidence required |
|---|---|---|---|
| `TO-1` | P0 | Instrument token usage by workflow phase | Baseline report for representative tasks |
| `TO-2` | P0 | Create shared core rules | Duplicate instruction removal with contract comparison |
| `TO-3` | P0 | Introduce the compact task envelope | Envelope validation tests |
| `TO-4` | P0 | Implement context version and delta handoffs | Multi-agent context-retention tests |
| `TO-5` | P0 | Remove parked modes from active loading | Routing and parked-mode tests |
| `TO-6` | P1 | Split mode-specific references | Before-and-after agent token measurements |
| `TO-7` | P1 | Introduce Brief, Standard and Deep modes | Mode-selection and escalation tests |
| `TO-8` | P1 | Produce patches instead of repeated full artifacts | Patch reconstruction tests |
| `TO-9` | P1 | Move deterministic checks into validators | Validator and agent-equivalence tests |
| `TO-10` | P2 | Add versioned caching | Cache key, lifetime and invalidation tests |
| `TO-11` | P2 | Evaluate model routing | Quality non-inferiority evaluation |

## 11. Highest-value low-risk changes

### 11.1 Establish one source of truth

Remove duplicated Story, Epic, Feature, Spike and ADR templates from individual agent files. Agents should reference one canonical contract.

### 11.2 Remove parked capabilities from active prompts

Daily coordination, sprint planning, capacity and retrospectives should not consume tokens while these routes remain parked.

### 11.3 Modularize the Technical Story Author

Move OAuth, API, status-code, installer and DevOps guidance into separate mode-specific references. Load one only when the task requires it.

### 11.4 Use versioned context deltas

Pass the Context Brief identifier, expected version and changed fields between agents. Reload complete context only when required.

### 11.5 Use patch-style outputs

Return only changed fields unless the caller explicitly requests a complete artifact.

## 12. Evaluation dataset

The baseline evaluation set should include at least:

- two roadmap-placement cases;
- two Product Story Author cases;
- two technical or foundation cases;
- two Epic-slicing cases;
- two Story Verifier cases;
- two multi-agent context-handoff cases.

Each workflow should include one small and one complex case.

The evaluation must compare complete tasks, including retrieval, handoffs, retries and final acceptance.

## 13. Pilot acceptance gates

The following are initial pilot thresholds, not performance claims.

| Measure | Required result |
|---|---:|
| Contract-valid outputs | 100% |
| Unauthorized mutations | 0% |
| Orphan Ready items | 0% |
| Unlabelled assumptions | 0% |
| Critical quality regressions | 0 |
| Context retention | At least 95% |
| Retry rate | Must not increase |
| Human rework | Must not increase |
| Token reduction per accepted outcome | Pilot target of at least 20% |

An optimization is accepted only when it passes the quality oracle and reduces completed-task token usage.

## 14. Recommended pilot

Start with the Technical Story Author because the existing review identifies it as the heaviest agent and already recommends separating its specialist checklists.

### Pilot steps

1. Measure current usage for one small and one complex technical task.
2. Record the complete output, source evidence, retries and handoffs.
3. Extract the specialist checklists into separate references.
4. Load only the reference matching the requested technical mode.
5. Keep the output contract and verification gates unchanged.
6. Run the same tasks against the optimized version.
7. Compare accepted outcome, coverage, evidence, retries and total tokens.
8. Apply the pattern to another agent only after equivalence is demonstrated.

## 15. Practices to avoid

- Do not replace the agent system with one compressed master prompt.
- Do not truncate context without classifying what was removed.
- Do not rely on summaries as the only evidence for important decisions.
- Do not load every checklist to avoid retrieval logic.
- Do not route work to smaller models before establishing a correctness baseline.
- Do not introduce caching without a version, key, lifetime and invalidation rule.
- Do not claim token savings using output size alone.
- Do not accept an optimization that increases retries or human rework.

## 16. Rollout sequence

```text
Baseline instrumentation
→ shared core contracts
→ compact task envelope
→ context delta handoffs
→ mode-specific references
→ adaptive execution modes
→ patch outputs
→ deterministic validators
→ caching and model-routing experiments
```

## 17. Draft decisions requiring confirmation

The following decisions should be confirmed before implementation:

1. The source of actual token-usage data for each model call.
2. The canonical location for shared schemas and agent references.
3. The first twelve evaluation cases.
4. The owner of context-version validation.
5. The acceptable human-review rubric for quality non-inferiority.
6. Whether token budgets should initially warn or hard-stop execution.

The recommended starting position is to use token budgets as warnings. Hard limits should be introduced only after representative measurements show that they do not truncate valid work.
