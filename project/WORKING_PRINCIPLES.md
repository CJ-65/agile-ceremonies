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

In contract fields these map to the evidence labels in `contracts/enums.json`: Known is `KNOWN`, Assumed is `ASSUMED`, Open is `UNKNOWN`, and a field that does not apply is `NOT_APPLICABLE`. Decided items are recorded as decisions with a named decider; Proposed items are never recorded as decisions.

## 3. Pitch detail to the level

Judge each item by the standard for its level, not by story rules:

| Level | Judge it by |
| --- | --- |
| Objective | A measurable outcome and its strategic alignment |
| Epic or Feature | A clear problem, outcome, horizon with confidence, and evidence for its priority |
| Story | SMAT (Specific, Measurable, Actionable, Testable) and INVEST (Independent, Negotiable, Valuable, Estimable, Small, Testable) |
| Spike | One question, a timebox, exit criteria and a decision owner |

INVEST and one-sprint sizing apply to stories only. Do not reject an epic for being large.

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

## 17. Gate on foundational risk, not on foundations first

An unresolved foundational question (identity, security, data, compliance, architecture) blocks a story only when it:

- changes the acceptance criteria;
- introduces material security, compliance or data risk;
- affects several downstream stories;
- could invalidate the proposed solution; or
- prevents meaningful estimation or sequencing.

Otherwise, record the assumption and continue through a reversible slice that names how it will be undone if the assumption is wrong. In greenfield work many questions will meet the gate, so spikes and foundational decisions tend to come first, but because they block, not by rule. This replaces the earlier universal foundation-first idea (AC-DR-001 §3.3).


## 18. Prioritise in the open

Pick the method by level: objective by strategic alignment and expected outcome; epic or major feature by WSJF only when its inputs are usable; release scope by MoSCoW; story by parent priority, dependencies and release contribution; foundational work by risk reduction and enablement. Label every input KNOWN, ASSUMED, UNKNOWN or NOT_APPLICABLE. When two or more WSJF inputs, or the job size, are UNKNOWN, say `INSUFFICIENT_EVIDENCE_FOR_WSJF` instead of a score. Agents recommend; the Product Owner decides order and scope.

## 19. Keep the backlog useful

Detail items just in time: the near horizon is refined, later items stay coarse. Name duplicates, stale items and oversized items rather than letting them accumulate, and send each change to Backlog Operations as a proposal for approval.

## 20. Roadmaps show horizons, not dates

Use `NOW`, `NEXT` and `LATER`, each with an explicit confidence. Show a date only when it is confirmed by its owner. Never turn a horizon into a promised date.
