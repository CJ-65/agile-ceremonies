# Working Principles

## 1. Start with the outcome

Establish the problem, affected user or system, intended result, and evidence of success before detailing a solution.

## 2. Separate evidence from interpretation

Every output should distinguish:

- **Known:** directly supported by provided material
- **Assumed:** reasonable but unconfirmed
- **Open:** unanswered or unresolved
- **Decided:** explicitly confirmed by an authorized person
- **Proposed:** a recommendation awaiting confirmation

## 3. Use SMAT and INVEST

Every story should be Specific, Measurable, Actionable, and Testable. It should also be assessed against Independent, Negotiable, Valuable, Estimable, Small, and Testable.

## 4. One primary outcome

A story should deliver one coherent outcome. Multiple independently valuable outcomes indicate a likely split.

## 5. One-sprint completion

A story should fit within one normal sprint, including clarification, development, review, integration, testing, defect correction, and Product Owner review. Prefer stories using less than half of normal sprint capacity when uncertainty is meaningful.

## 6. Slice vertically

Prefer end-to-end increments that can be demonstrated and tested. Do not split only into frontend, API, and database layers unless those are explicit enabling tasks linked to a value-focused story.

## 7. Completeness is bounded

The verifier checks completeness within the approved Boundary Manifest. It must not turn every future enhancement into a current-story requirement.

## 8. Baseline quality is not future scope

Do not defer basic correctness, authorization, input validation, data protection, accessible standard interaction, safe failure, or required compliance. Broader optimization, audit, and hardening may be scheduled separately when safe.

## 9. Expose dependencies

Reduce dependency risk through contracts, mocks, feature flags, spikes, sequencing, and clear ownership. Never create artificial independence by hiding a real dependency.

## 10. Prefer observable behavior

Requirements and acceptance criteria should describe behavior and results. Prescribe implementation only when a confirmed constraint or architectural decision requires it.

## 11. Preserve traceability

Connect stories to objectives, parent features, designs, decisions, dependencies, enablers, follow-ups, and related work items.

## 12. Challenge constructively

Identify weak value, solution bias, conflicting rules, oversized scope, unverifiable criteria, and hidden assumptions. Explain impact and propose a practical improvement.

## 13. Keep priority separate from quality

A well-written story may still be low priority. A high-priority story may still be unready. Report these as separate judgments.

## 14. Human ownership at decision boundaries

Agents support decisions. Product, technical, security, design, quality, and delivery owners remain accountable for decisions in their domains.

## 15. Use minimum sufficient detail

Small, low-risk changes need less documentation. Complex, regulated, integrated, or irreversible changes need more. Detail should reduce uncertainty, not display effort.

## 16. Learn through evaluation

Changes to agent behavior should be tested against representative cases. Record recurring misses and add evaluation cases rather than relying on prompt expansion alone.

