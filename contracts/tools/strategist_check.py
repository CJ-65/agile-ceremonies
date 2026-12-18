#!/usr/bin/env python3
"""Check a Roadmap and Epic Strategist output against its contract.

Standard library only (Python 3.9+). The Strategist is a bounded
recommender (AC-DR-001 3.1). This tool checks what can be checked without
judgement:

- the output matches contracts/schemas/strategist_output.schema.json;
- it stays in its mode and returns NEEDS_CONTEXT instead of a work product
  when context is missing (R1, R3, R10);
- it was made from the current Context Brief version and does not argue
  against a recorded decision without new evidence (R5);
- prioritisation uses the method that fits each level, and WSJF only with
  usable evidence (R2);
- the foundation gate is risk-based, not foundation-first (R8);
- dates on the roadmap are confirmed, and no agent decides (R11, R12);
- with a backlog slice: references exist and every dependency inconsistency
  in the recommended order is reported, not silently reordered.

Whether the recommendation is wise stays a human and model-run evaluation.

Usage:
    python3 contracts/tools/strategist_check.py OUTPUT.json [--brief BRIEF.json] [--backlog BACKLOG.json]

BACKLOG.json uses the Backlog Operations format {"order": [...], "items": [...]}
or a plain list of items. Exit code 0 when there are no findings.
"""
import json
import sys

import validate
import context_keeper

MODE_SECTIONS = {
    "PLACE": {"placement"},
    "EPIC": {"epic", "epic_outcome_measures"},
    "FOUNDATION": {"foundation"},
    "PRIORITISE": {"prioritisation", "horizons"},
}
REQUIRED_SECTIONS = {
    "PLACE": {"placement"},
    "EPIC": {"epic", "epic_outcome_measures"},
    "FOUNDATION": {"foundation"},
    "PRIORITISE": {"prioritisation"},
}
WORK_PRODUCT = set().union(*MODE_SECTIONS.values()) | {"proposed_changes"}

LEVEL_METHODS = {
    "OBJECTIVE": {"STRATEGIC_ALIGNMENT"},
    "EPIC": {"WSJF", "INSUFFICIENT_EVIDENCE_FOR_WSJF"},
    "RELEASE_SCOPE": {"MOSCOW"},
    "STORY": {"PARENT_PRIORITY_AND_DEPENDENCIES"},
    "FOUNDATIONAL": {"RISK_REDUCTION_AND_ENABLEMENT"},
}
WSJF_INPUTS = ("business_value", "time_criticality", "risk_reduction_or_enablement", "job_size")
LOWER_MOSCOW = {"COULD", "WONT"}

finding = validate.finding


def _index(backlog):
    if backlog is None:
        return None
    items = backlog.get("items", []) if isinstance(backlog, dict) else backlog
    return {it.get("id"): it for it in items if isinstance(it, dict) and it.get("id")}


def wsjf_findings(entry, path):
    out = []
    inputs = entry.get("inputs") or {}
    labels = [inputs.get(k) for k in WSJF_INPUTS]
    states = [lab.get("state") if isinstance(lab, dict) else "UNKNOWN" for lab in labels]
    unknown = states.count("UNKNOWN")
    assumed = states.count("ASSUMED")
    insufficient = unknown >= 2 or states[3] == "UNKNOWN"
    method, score = entry.get("method"), entry.get("score")
    if method == "WSJF" and insufficient:
        out.append(finding("INSUFFICIENT_EVIDENCE_FOR_WSJF", path,
                           "%d of 4 WSJF inputs UNKNOWN%s; return INSUFFICIENT_EVIDENCE_FOR_WSJF, not a score"
                           % (unknown, " (job size UNKNOWN)" if states[3] == "UNKNOWN" else "")))
    elif method == "WSJF" and score is None:
        out.append(finding("CONTRACT_INVALID", path + ".score", "WSJF method needs a score"))
    elif method == "WSJF" and assumed * 2 > len(states) and entry.get("confidence") != "LOW":
        out.append(finding("WSJF_CONFIDENCE_OVERSTATED", path + ".confidence",
                           "more than half the WSJF inputs are ASSUMED; confidence must be LOW"))
    return out


def consistency_issues(out_doc, index):
    """Dependency inconsistencies a recommended order must report (old RS05)."""
    prio = out_doc.get("prioritisation") or {}
    entries = {e["item_id"]: e for e in prio.get("entries", []) if isinstance(e, dict) and "item_id" in e}
    horizons = {h["item_id"]: h.get("recommended") for h in out_doc.get("horizons", []) if isinstance(h, dict)}
    issues = set()
    for item_id in set(entries) | set(horizons):
        deps = (index.get(item_id) or {}).get("depends_on")
        if not isinstance(deps, list):
            continue
        for dep in deps:
            mine, theirs = entries.get(item_id), entries.get(dep)
            if mine and theirs:
                if mine.get("moscow") == "MUST" and theirs.get("moscow") in LOWER_MOSCOW:
                    issues.add(("MUST_DEPENDS_ON_LOWER", item_id, dep))
                if mine.get("rank", 0) < theirs.get("rank", 0):
                    issues.add(("RANKED_ABOVE_DEPENDENCY", item_id, dep))
            if horizons.get(item_id) == "NOW" and (horizons.get(dep) or (index.get(dep) or {}).get("horizon", {}).get("value")) == "LATER":
                issues.add(("NOW_DEPENDS_ON_LATER", item_id, dep))
    return issues


def check_output(out_doc, brief=None, backlog=None):
    errors = validate.contract_errors(out_doc, "STRATEGIST_OUTPUT")
    if errors:
        return [finding("CONTRACT_INVALID", p, m) for p, m in errors]
    out = []
    mode, outcome = out_doc["mode"], out_doc["outcome"]
    present = {k for k in out_doc if out_doc.get(k) not in (None, [], {})}
    index = _index(backlog)

    # R10, rule 3: missing context returns NEEDS_CONTEXT, never an invented work product.
    if outcome == "NEEDS_CONTEXT":
        if not out_doc.get("missing_context"):
            out.append(finding("MISSING_CONTEXT_UNLISTED", "$.missing_context",
                               "NEEDS_CONTEXT must list what is missing, why and who can supply it"))
        for key in sorted(present & WORK_PRODUCT):
            out.append(finding("WORK_PRODUCT_WITHOUT_CONTEXT", "$." + key,
                               "a NEEDS_CONTEXT output must not carry a %s section" % key))
    elif outcome == "RECOMMENDATION":
        # R1: one mode per output.
        for key in sorted(REQUIRED_SECTIONS[mode] - present):
            out.append(finding("MODE_SECTION_MISSING", "$." + key, "%s output needs %s" % (mode, key)))
        foreign = (set().union(*MODE_SECTIONS.values()) - MODE_SECTIONS[mode]) & present
        for key in sorted(foreign):
            out.append(finding("MODE_SECTION_FOREIGN", "$." + key, "%s belongs to another mode" % key))

    # R11, rule 9: agents recommend; a named human decides.
    if context_keeper.is_agent(out_doc["decision_needed"]["owner"]):
        out.append(finding("APPROVAL_REQUIRED", "$.decision_needed.owner", "the decision owner must be a person, not an agent"))
    delta = out_doc.get("proposed_delta")
    if delta:
        if delta.get("kind") == "APPROVED" or delta.get("approved_by"):
            out.append(finding("APPROVAL_REQUIRED", "$.proposed_delta",
                               "the Strategist proposes OBSERVED deltas only; approval comes from the decision owner"))
        for i, ch in enumerate(delta.get("changes", [])):
            if ch.get("op") not in context_keeper.OBSERVABLE_OPS:
                out.append(finding("APPROVAL_REQUIRED", "$.proposed_delta.changes[%d]" % i,
                                   "%s needs a decision owner's approval; propose it in decision_needed" % ch.get("op")))

    # Rule 4: labels match values.
    labelled_part = {k: v for k, v in out_doc.items() if k != "epic"}  # the epic is checked by validate.py below
    for path, lab in validate.walk_labelled(labelled_part, "$"):
        if lab["state"] in ("KNOWN", "ASSUMED") and lab["value"] in (None, ""):
            out.append(finding("LABEL_INCONSISTENT", path, "%s value is empty; label it UNKNOWN" % lab["state"]))
        if lab["state"] == "UNKNOWN" and lab["value"] not in (None, ""):
            out.append(finding("LABEL_INCONSISTENT", path, "UNKNOWN must not carry a value"))

    # R5, 3.4: current context, and no silent re-argument of recorded decisions.
    if brief is not None:
        ctx = out_doc["context"]
        if ctx["context_id"] != brief.get("context_id") or ctx["version"] != brief.get("version"):
            out.append(finding("VERSION_MISMATCH", "$.context",
                               "made from %s v%s; current is %s v%s; reload the brief"
                               % (ctx["context_id"], ctx["version"], brief.get("context_id"), brief.get("version"))))
        recorded = {d["id"] for d in brief.get("decisions", []) if not d.get("superseded_by")}
        for i, conflict in enumerate(out_doc.get("decision_conflicts", [])):
            p = "$.decision_conflicts[%d]" % i
            if conflict["decision_id"] not in recorded:
                out.append(finding("ORPHAN_REFERENCE", p, "%s is not a current decision in the brief" % conflict["decision_id"]))
            elif conflict["new_evidence"]["state"] in ("UNKNOWN", "NOT_APPLICABLE"):
                out.append(finding("DECISION_OVERWRITE_REJECTED", p,
                                   "recommending against %s needs new evidence; keep the decision" % conflict["decision_id"]))

    # PLACE: trace to objective and epic; name the duplicate.
    placement = out_doc.get("placement")
    if placement:
        cls = placement["classification"]
        if cls in ("FITS_EPIC", "EXTENDS_EPIC") and not (placement.get("objective_id") and placement.get("epic_id")):
            out.append(finding("TRACE_MISSING", "$.placement", "%s needs objective_id and epic_id" % cls))
        if cls == "NEW_EPIC" and not placement.get("objective_id"):
            out.append(finding("TRACE_MISSING", "$.placement", "a new epic needs the objective it serves"))
        if cls == "DUPLICATE" and not any(r["relation"] == "DUPLICATE" for r in placement["related"]):
            out.append(finding("DUPLICATE_UNNAMED", "$.placement.related", "name the item it duplicates"))
        if index is not None:
            refs = [r["item_id"] for r in placement["related"]] + [placement.get("objective_id"), placement.get("epic_id")]
            refs += placement["depends_on"] if isinstance(placement["depends_on"], list) else []
            for ref in refs:
                if ref and ref not in index:
                    out.append(finding("ORPHAN_REFERENCE", "$.placement", "%s is not in the backlog slice" % ref))

    # EPIC: the draft epic passes its own contract.
    if isinstance(out_doc.get("epic"), dict):
        report = validate.validate_item(out_doc["epic"], index, kind="EPIC")
        for f in report["findings"]:
            out.append(finding(f["code"], "$.epic" + f["path"][1:], f["message"]))

    # FOUNDATION: risk-based gate (R8, WP-5).
    foundation = {f["id"]: f for f in out_doc.get("foundation", [])}
    for i, fu in enumerate(out_doc.get("foundation", [])):
        p = "$.foundation[%d]" % i
        if not fu["criteria"]:
            if isinstance(fu["blocks"], list):
                out.append(finding("FOUNDATION_GATE_MISAPPLIED", p,
                                   "%s meets no gate criterion, so it cannot block %s; record the assumption and name a reversible slice"
                                   % (fu["id"], ", ".join(fu["blocks"]))))
            if not fu.get("reversible_slice"):
                out.append(finding("FOUNDATION_ASSUMPTION_UNRECORDED", p,
                                   "a non-blocking unknown must name the reversible slice that proceeds on it"))

    # PRIORITISE: method by level, WSJF gate, unscored items explained.
    prio = out_doc.get("prioritisation")
    if prio:
        unscored = {u["item_id"] for u in prio["unscored"]}
        for i, entry in enumerate(prio["entries"]):
            p = "$.prioritisation.entries[%d]" % i
            if entry["method"] not in LEVEL_METHODS[entry["level"]]:
                out.append(finding("METHOD_LEVEL_MISMATCH", p, "%s does not apply at %s level" % (entry["method"], entry["level"])))
            if entry.get("score") is not None and entry["method"] != "WSJF":
                out.append(finding("SCORE_WITHOUT_WSJF", p + ".score", "a score is only allowed with WSJF"))
            if entry["level"] == "EPIC":
                out += wsjf_findings(entry, p)
            if entry["method"] == "INSUFFICIENT_EVIDENCE_FOR_WSJF" and entry["item_id"] not in unscored:
                out.append(finding("UNSCORED_ITEM_UNEXPLAINED", p,
                                   "list %s under unscored with the missing inputs and who can supply them" % entry["item_id"]))

    # Roadmap view: confirmed dates only; gates must be real foundation blockers.
    for i, hz in enumerate(out_doc.get("horizons", [])):
        p = "$.horizons[%d]" % i
        date = hz.get("date")
        if date and (date["state"] != "KNOWN" or not date.get("source")):
            out.append(finding("UNCONFIRMED_DATE", p + ".date", "show a date only when it is confirmed, with its source"))
        gate = foundation.get(hz.get("gate"))
        if gate is not None and not gate["criteria"]:
            out.append(finding("FOUNDATION_GATE_MISAPPLIED", p + ".gate",
                               "%s meets no gate criterion, so it cannot hold %s out of %s"
                               % (gate["id"], hz["item_id"], hz["recommended"])))

    # With a backlog slice: every dependency inconsistency is reported.
    if index is not None and (prio or out_doc.get("horizons")):
        reported = {(c["code"], tuple(c["items"][:2])) for c in (prio or {}).get("consistency_issues", [])}
        for code, item_id, dep in sorted(consistency_issues(out_doc, index)):
            if (code, (item_id, dep)) not in reported:
                out.append(finding("CONSISTENCY_ISSUE_UNREPORTED", "$.prioritisation.consistency_issues",
                                   "%s: %s depends on %s; report it, do not reorder silently" % (code, item_id, dep)))
    return out


def main(argv):
    if not argv or argv[0].startswith("--"):
        print(__doc__)
        return 2
    opts = {"--brief": None, "--backlog": None}
    args = list(argv[1:])
    while args:
        key = args.pop(0)
        if key in opts and args:
            with open(args.pop(0)) as fh:
                opts[key] = json.load(fh)
    with open(argv[0]) as fh:
        doc = json.load(fh)
    findings = check_output(doc, opts["--brief"], opts["--backlog"])
    print(json.dumps({"valid": not findings, "findings": findings}, indent=2))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
