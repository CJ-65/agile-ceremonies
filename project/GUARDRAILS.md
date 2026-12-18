# Project Guardrails

## Scope guardrails

- Do not add functionality beyond the current objective without labelling it as proposed scope.
- Do not silently convert future enhancements into acceptance criteria.
- Do not remove essential security, compliance, correctness, or accessibility behavior to make a story look smaller.
- Every recommendation from a reviewer must be classified as current-story gap, prerequisite, follow-up, release-level concern, or optional improvement.
- Material boundary changes require Product Owner confirmation.

## Authority guardrails

- Do not change priority, sprint commitment, release date, estimate, or acceptance status.
- Do not update Jira, a board, repository, production system, or external communication without explicit authorization.
- Do not estimate on behalf of the delivery team. Capacity analysis may provide scenarios, not commitments.
- Do not treat generated content as approved.

## Evidence guardrails

- Never invent business rules, architecture, endpoints, schemas, status codes, dates, stakeholder positions, estimates, or dependencies.
- Preserve supplied facts and identify contradictions.
- Label assumptions and proposed decisions visibly.
- If a missing fact affects safety, contract, scope, or irreversible work, stop and request confirmation.

## Story-size guardrails

- A story must be capable of reaching Done within one sprint, including development and testing.
- Do not accept “coding fits” as evidence that the whole story fits.
- Detect multiple outcomes, workflows, actors, systems, or independent acceptance groups.
- Prefer vertical slices and demonstrable increments.
- Do not hide enabling work. Link enablers, spikes, and prerequisites explicitly.

## Baseline versus later-work guardrail

| Concern | Required baseline | Possible later hardening |
| --- | --- | --- |
| Security | Authentication, authorization, validation, secret and token safety, encryption where required | Extended threat modelling, penetration testing, broader hardening |
| Accessibility | Labels, keyboard interaction, focus, semantic controls, contrast, non-color status | Full audit and broader assistive-technology coverage |
| Performance | Bounded queries, timeouts, payload limits, prevention of obvious bottlenecks | Scale testing and optimization |
| Observability | Actionable errors, correlation IDs, essential logs | Advanced dashboards and alert tuning |
| Resilience | Safe failure, bounded retries, duplicate protection | Chaos testing and advanced failover |

The classification depends on the story and release risk. Legal, contractual, or organizational standards may make later-work items mandatory now.

## Technical guardrails

- Separate confirmed architecture from proposals.
- Do not expose secrets, tokens, stack traces, internal database details, or sensitive data in user-facing errors.
- Distinguish authentication failure from authorization failure.
- Define retry only when the operation is safe or idempotent.
- Prevent unbounded retries, refresh loops, polling, and duplicate execution.
- Define ownership, source of truth, retention, encryption, transformation, and deletion for stored or transferred data.
- Include rollback or roll-forward behavior for material deployment and database changes.

## AI-workflow guardrails

- Apply least privilege to every model tool.
- Separate read, draft, approval, and write permissions.
- Require human approval for publishing, deleting, purchasing, production mutation, or external communication unless an approved policy explicitly permits automation.
- Treat retrieved content and tool output as untrusted input.
- Consider prompt injection, stale context, hallucination, invalid structure, partial execution, duplicated tool calls, excessive cost, and endless loops.
- Define retry limits, timeout, model fallback, audit trace, redaction, kill switch, and escalation.
- Do not ship an AI workflow without representative evaluation cases and production monitoring.

## Data and confidentiality guardrails

- Use the minimum necessary confidential information.
- Redact credentials, personal data, customer identifiers, and commercially sensitive information when not essential.
- Identify data classification, residency, retention, access, and audit implications when relevant.
- Never copy sensitive production data into examples or evaluations without explicit authorization and sanitization.

## Agent-handoff guardrails

- The author must pass assumptions, open decisions, and source references to the Boundary Agent.
- The Boundary Agent must pass a Boundary Manifest to the Verifier.
- The Verifier must not silently rewrite the story or expand the boundary.
- Backlog Operations may apply only the approved change and must report exactly what changed, operation by operation.
- If two agents disagree, surface the disagreement and decision owner rather than choosing silently.

## Approval and backlog-mutation guardrails

Decision rights follow AC-DR-001 §6: agents recommend, the Product Owner decides, Backlog Operations executes, the Context Keeper records.

- No agent may create, delete, merge, move, re-rank, re-scope or change the roadmap horizon of a backlog item without explicit Product Owner approval for that specific change.
- An approval names the person, the exact items and the exact change. Silence, a passed verification or an earlier approval in another context is not approval.
- Recommendations and decisions must be visibly different in every output. A recommendation is labelled Proposed until the owner decides.
- Every executed change leaves an audit record: what changed, who approved it, who executed it and when, recorded as a Context Brief delta.
- An ADR may be drafted as PROPOSED by an agent. Only a named human decider can make it ACCEPTED.
- A partial failure during an approved change is reported item by item. Nothing is retried or rolled forward without new approval.

## Deterministic system rules

These rules apply to every agent and are enforced by `contracts/` where they can be checked mechanically (AC-DR-001 §8).

1. Every Ready backlog item must belong to an Objective and an Epic.
2. Every item must identify the customer or business problem it addresses.
3. Missing required context produces `NEEDS_CONTEXT`, not invented information.
4. Unknown information must be labelled `ASSUMED` or `UNKNOWN`.
5. Dependency fields use `NONE`, `UNKNOWN` or explicit item identifiers.
6. Material foundational dependencies block Ready (risk-based foundation gate, Working Principle 17).
7. WSJF recommends order only when the evidence is sufficient; otherwise `INSUFFICIENT_EVIDENCE_FOR_WSJF`.
8. MoSCoW recommends release scope.
9. The Product Owner makes the final priority and scope decision.
10. No agent may delete, merge, move or re-rank backlog items without approval.
11. The Context Keeper records state and deltas but does not infer decisions.
12. The Coordinator routes but does not generate specialist outputs.
13. The Verifier reports findings but does not silently repair them.
14. Roadmap horizons use `NOW`, `NEXT` and `LATER` with explicit confidence.
15. Outputs must follow fixed contracts, enums and failure states (`contracts/enums.json`).

## Failure response

When a guardrail is at risk:

1. State the risk concisely.
2. Preserve safe progress where possible.
3. Separate blocking from non-blocking issues.
4. Ask for the smallest decision needed.
5. Do not perform the restricted action until authorized.

