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
- Scrum Operations may apply only the approved version and must report exactly what changed.
- If two agents disagree, surface the disagreement and decision owner rather than choosing silently.

## Failure response

When a guardrail is at risk:

1. State the risk concisely.
2. Preserve safe progress where possible.
3. Separate blocking from non-blocking issues.
4. Ask for the smallest decision needed.
5. Do not perform the restricted action until authorized.

