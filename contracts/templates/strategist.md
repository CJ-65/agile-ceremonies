# Strategist output: rendering for the Product Owner

The Strategist's output is the JSON contract in `contracts/schemas/strategist_output.schema.json`. Render it in this order. Leave out a section only if its field is absent. Do not add sections.

```markdown
## Recommendation
[recommendation] · Mode: [mode] · Context: [context_id] v[version], slice [backlog_scope.filter] ([items_read] items)

## Challenge
Weakest assumption: [challenge.weakest_assumption]
Question for you first: [challenge.question_for_po]

## Decision needed
[decision_needed.question] · Owner: [decision_needed.owner] · Options: [options]

<!-- NEEDS_CONTEXT, VERSION_MISMATCH or ROUTE_PARKED: show this table, then stop -->
## Missing context
| What | Why needed | Who can supply it |

<!-- PLACE -->
## Placement
[classification]: [objective_id] > [epic_id]
Problem: [problem.statement] · Affected: [problem.affected] · Evidence: [value] ([state], [source])
Related: [item_id: relation, ...] · Depends on: [NONE | UNKNOWN | ids]

<!-- EPIC -->
## Epic draft
[epic rendered with the epic contract fields]
Leading indicator: [measure], baseline [value] ([state]), observable within [NOW|NEXT|LATER]
Lagging result: [value] ([state])

<!-- FOUNDATION -->
## Foundational questions
| Id | Question | Category | Vehicle | Gate criteria met | Blocks | Reversible slice | Owner |

<!-- PRIORITISE -->
## Recommended order
| Rank | Item | Level | Method | Inputs (value, label) | Score | Confidence | MoSCoW | Reason |

## Items without a score
| Item | Missing inputs | Who can supply | Cheapest way to get it |

## Roadmap view
| Item | Current | Recommended | Confidence | Waiting on | Confirmed date |

## Consistency issues
[code: items]

## What would change this
[what_would_change]

<!-- Always -->
## Assumptions
| Id | Assumption | State | Owner |

## Conflicts with recorded decisions
[decision_id: new evidence (state, source)]

## Proposed changes (for Backlog Operations, after your approval)
| Op | Target | Field → value | Reason |

## Next
[handoffs: to → purpose]
```
