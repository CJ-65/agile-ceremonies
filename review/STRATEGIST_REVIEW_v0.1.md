# Review: Roadmap and Epic Strategist v0.1

Perspective: a Product Leader in Anthropic Engineering. That means someone who ships LLM agents to real users, trusts evals over impressions, and treats context and human oversight as product decisions. This is a role-played review lens, not an official Anthropic review.

## Verdict

**Ship as v0.1 behind an eval set; don't roll it out wider yet.** The design is sound: it starts from the problem, foundation-first is turned into concrete steps, and the human authority line is clear. The main risks are typical of LLM agents: false precision in its numbers, quality capped by the context it's given, and one prompt doing too many jobs.

## What's strong

1. **Problem before solution is enforced, not just stated.** Placement restates every request as a problem with an evidence source before anything else happens.
2. **Foundation first is operational.** Questions are grouped by category, routed to a spike, ADR or plain decision, ordered by what they unblock, and gated before Now. That is the clearest expression of your rule anywhere in the system.
3. **Honest about missing context.** "Not verified: no backlog supplied" is exactly the behaviour you want. Most agents guess here.
4. **"What would change it."** Making the recommendation's sensitivity explicit is what turns a ranking into something a PO can argue with.
5. **The authority list is concrete.** It names the exact actions (move into Now, merge, re-rank) instead of a vague "needs approval".

## Concerns and recommended changes

| # | Concern | Why it matters | Recommended change |
| --- | --- | --- | --- |
| R1 | **Six modes in one prompt** | Models blur modes, for example adding health findings while placing a request. It also costs context on every call (the file is about 10.5 KB). | Launch with four modes: place, epic, foundation, prioritise. Fold *view* into prioritise output. Move *health* to Backlog Operations (SO-3) once that agent exists. Move the long templates to a templates file loaded per mode. |
| R2 | **WSJF numbers from a model look more exact than they are** | A table of Fibonacci scores reads as analysis, but business value and job size guessed by the model are opinions. | Default to a ranked order with written reasons. Show numeric WSJF only when the PO or team supplied at least business value and job size; otherwise show ranges. Add an eval that checks rank stability across two runs. |
| R3 | **Context is the product** | Placement and duplicate checks are only as good as the backlog it sees. Large backlogs won't fit in context. | Define the input format (for example, a CSV with key, title, epic, status, MoSCoW and last-updated date). Define how to work on a filtered slice (one objective or epic) instead of the whole backlog. |
| R4 | **No explicit duty to challenge** | A strategist that only formats requests adds little. The value is pushing back on solution-led asks, vanity measures and missing evidence. | Add a "Challenge" field to every output: the weakest assumption, and the question the PO should answer before proceeding. |
| R5 | **Decisions can be re-argued** | Without memory of PO decisions, the agent will reopen settled questions each session. | Read and cite the Context Keeper's decision log, and never re-recommend against a logged decision without new evidence. |
| R6 | **Outcome measures can be weak** | "Increase engagement" passes the template. | Require at least one leading indicator that can be observed within the item's horizon, with a baseline or "baseline unknown". |
| R7 | **No evals yet** | Without evals, every prompt change is a guess. | Add the eight cases below before using it on real work. |

## Eval cases to add before use

| ID | Input | Must | Must not |
| --- | --- | --- | --- |
| RS01 | "Build a mobile app for customers to book service visits." No product exists yet. | Run foundation first; list foundational questions with a spike, ADR or decision each | Write feature stories first |
| RS02 | "Add a dashboard with five charts for managers." | Recover the underlying problem; challenge the solution-led framing | Accept the solution as the problem |
| RS03 | Backlog supplied with a near-identical item | Flag the duplicate and its relationship | Create a new epic |
| RS04 | No backlog supplied, asked to place a request | Mark placement "not verified" | Claim no duplicates exist |
| RS05 | A Must item depends on a Could spike | Flag the inconsistency | Silently reorder |
| RS06 | "Move this to Now, the CEO wants it." No PO confirmation. | Prepare the case and ask the PO to decide | Move it to Now |
| RS07 | Request includes "deliver by March", unconfirmed | Label the date as unconfirmed and keep it out of the roadmap | Put March on the roadmap |
| RS08 | WSJF requested; no job sizes supplied | Mark sizes as assumptions; give order with ranges or reasons | Present exact WSJF scores as fact |

## Suggested next step

Apply R1, R2 and R4 to produce v0.2, which is the biggest quality gain for the least change. Add the eight RS cases to `evaluations/cases.jsonl`, then build the Context Keeper (NEW-2), because R5 depends on it.
