#!/usr/bin/env python3
"""Check a Boundary and Slicing epic map (/scope epic) against its contract.

Standard library only (Python 3.9+). What it checks without judgement:

- the map matches contracts/schemas/epic_map.schema.json;
- missing context returns NEEDS_CONTEXT, never an invented map (rule 3);
- it was made from the current Context Brief version;
- every backbone step is served by a slice, and every reference resolves;
- MoSCoW sets release scope only: no slice carries a score, WONT has a
  reason, every release line has a MUST, and a MUST never waits on a lower
  slice in its release or on a WONT slice, nor on a later release (BS-1, BS-2);
- a foundations slice appears only where the risk-based gate applies, and
  every unknown that meets the gate is resolved by a slice that comes first;
  an unknown that meets no criterion proceeds on a reversible slice (BS-4);
- the Product Owner, not an agent, owns the decision (rule 9).

Whether the map is a good decomposition stays a human and model-run
evaluation.

Usage:
    python3 contracts/tools/epic_map_check.py MAP.json [--brief BRIEF.json]

Exit code 0 when there are no findings.
"""
import json
import sys

import validate
import context_keeper

finding = validate.finding
WORK_PRODUCT = ("backbone", "releases", "slices")
SCORE_KEYS = {"wsjf", "wsjf_score", "score", "cost_of_delay", "job_size", "rank"}
LOWER = {"MUST": {"SHOULD", "COULD", "WONT"}, "SHOULD": {"COULD", "WONT"}, "COULD": {"WONT"}, "WONT": set()}


def _score_findings(doc):
    out = []
    for i, sl in enumerate(doc.get("slices") or []):
        if isinstance(sl, dict):
            for key in sorted(SCORE_KEYS & set(sl)):
                out.append(finding("SCORE_ON_SLICE", "$.slices[%d].%s" % (i, key),
                                   "slices are scoped with MoSCoW per release, never scored"))
    return out


def check_map(doc, brief=None):
    scored = _score_findings(doc)
    if scored:
        return scored
    errors = validate.contract_errors(doc, "EPIC_MAP")
    if errors:
        return [finding("CONTRACT_INVALID", p, m) for p, m in errors]
    out = []
    present = {k for k in WORK_PRODUCT if doc.get(k)}

    if context_keeper.is_agent(doc["decision_needed"]["owner"]):
        out.append(finding("APPROVAL_REQUIRED", "$.decision_needed.owner",
                           "an agent cannot own the decision; the Product Owner decides"))

    if brief is not None and brief.get("version") != doc["context"]["version"]:
        if doc["outcome"] != "VERSION_MISMATCH":
            out.append(finding("VERSION_MISMATCH", "$.context.version",
                               "made from v%s, brief is v%s" % (doc["context"]["version"], brief.get("version"))))

    if doc["outcome"] != "MAP":
        if doc["outcome"] == "NEEDS_CONTEXT" and not doc.get("missing_context"):
            out.append(finding("MISSING_CONTEXT_UNLISTED", "$.missing_context",
                               "NEEDS_CONTEXT must list what is missing, why and who can supply it"))
        for key in sorted(present):
            out.append(finding("WORK_PRODUCT_WITHOUT_CONTEXT", "$." + key,
                               "a %s output must not carry %s" % (doc["outcome"], key)))
        return out

    for key in ("epic_outcome",) + WORK_PRODUCT:
        if not doc.get(key):
            out.append(finding("MAP_SECTION_MISSING", "$." + key, "a MAP needs %s" % key))
    if out:
        return out

    steps = [s["id"] for s in doc["backbone"]]
    releases = [r["id"] for r in doc["releases"]]
    rel_pos = {r: i for i, r in enumerate(releases)}
    slices = {s["id"]: s for s in doc["slices"]}
    unknowns = {u["id"]: u for u in doc.get("foundation_unknowns") or []}

    # Backbone coverage and references (BS-1).
    served = set()
    for i, sl in enumerate(doc["slices"]):
        p = "$.slices[%d]" % i
        for st in sl["steps"]:
            if st not in steps:
                out.append(finding("ORPHAN_REFERENCE", p + ".steps", "%s is not on the backbone" % st))
        if sl["moscow"] != "WONT":
            served.update(sl["steps"])
        if sl["release"] not in rel_pos:
            out.append(finding("ORPHAN_REFERENCE", p + ".release", "%s is not a release line" % sl["release"]))
        if isinstance(sl["depends_on"], list):
            for dep in sl["depends_on"]:
                if dep.startswith("SLICE-") and dep not in slices:
                    out.append(finding("ORPHAN_REFERENCE", p + ".depends_on", "%s is not in the map" % dep))
        if sl["kind"] != "FOUNDATION" and not sl["steps"]:
            out.append(finding("SLICE_NOT_VERTICAL", p + ".steps", "a story or enabler slice serves at least one backbone step"))
    for st in steps:
        if st not in served:
            out.append(finding("STEP_UNCOVERED", "$.backbone", "%s has no slice in any release" % st))

    # MoSCoW for release scope only (BS-2).
    for i, sl in enumerate(doc["slices"]):
        p = "$.slices[%d]" % i
        if sl["moscow"] == "WONT" and not sl.get("wont_reason"):
            out.append(finding("WONT_WITHOUT_REASON", p + ".wont_reason", "WONT (this increment) needs a reason"))
        if isinstance(sl["depends_on"], list):
            for dep in sl["depends_on"]:
                other = slices.get(dep)
                if not other:
                    continue
                same_release = other["release"] == sl["release"]
                if (same_release and other["moscow"] in LOWER[sl["moscow"]]) or (
                        other["moscow"] == "WONT" and sl["moscow"] != "WONT"):
                    out.append(finding("MUST_DEPENDS_ON_LOWER", p + ".depends_on",
                                       "%s (%s) depends on %s (%s)" % (sl["id"], sl["moscow"], dep, other["moscow"])))
                if rel_pos.get(other["release"], -1) > rel_pos.get(sl["release"], -1):
                    out.append(finding("RELEASE_ORDER_CONFLICT", p + ".depends_on",
                                       "%s in %s depends on %s in later %s" % (sl["id"], sl["release"], dep, other["release"])))
    for r in releases:
        if not any(s["release"] == r and s["moscow"] == "MUST" for s in doc["slices"]):
            out.append(finding("RELEASE_WITHOUT_MUST", "$.releases", "%s has no MUST slice" % r))

    # Risk-based foundation gate (BS-4, AC-DR-001 3.3).
    addressed = {}
    for i, sl in enumerate(doc["slices"]):
        p = "$.slices[%d]" % i
        if sl["kind"] != "FOUNDATION":
            if sl.get("addresses"):
                out.append(finding("FOUNDATION_GATE_MISAPPLIED", p + ".addresses", "only a FOUNDATION slice addresses unknowns"))
            continue
        gating = [u for u in sl.get("addresses") or [] if u in unknowns and unknowns[u]["criteria"] and not unknowns[u]["resolved"]]
        for u in sl.get("addresses") or []:
            if u not in unknowns:
                out.append(finding("ORPHAN_REFERENCE", p + ".addresses", "%s is not a listed foundational unknown" % u))
            addressed.setdefault(u, []).append(sl)
        if not gating:
            out.append(finding("FOUNDATION_GATE_MISAPPLIED", p,
                               "a foundations slice needs an unresolved unknown that meets a gate criterion"))
        if not sl.get("vehicle"):
            out.append(finding("FOUNDATION_VEHICLE_MISSING", p + ".vehicle", "say whether it is a SPIKE, ADR or DECISION"))
    for uid, u in unknowns.items():
        if u["resolved"]:
            continue
        if u["criteria"]:
            if uid not in addressed:
                out.append(finding("FOUNDATION_BLOCKER_UNPLACED", "$.foundation_unknowns",
                                   "%s meets the gate but no foundations slice resolves it" % uid))
                continue
            first = min(rel_pos.get(s["release"], 99) for s in addressed[uid])
            for sl in doc["slices"]:
                if sl["kind"] != "FOUNDATION" and sl["moscow"] != "WONT" and rel_pos.get(sl["release"], 99) < first:
                    out.append(finding("FOUNDATION_BLOCKER_UNPLACED", "$.foundation_unknowns",
                                       "%s is resolved in a later release than %s" % (uid, sl["id"])))
                    break
        elif not u.get("reversible_slice"):
            out.append(finding("FOUNDATION_ASSUMPTION_UNRECORDED", "$.foundation_unknowns",
                               "%s meets no criterion: name the reversible slice that proceeds on it" % uid))
    return out


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    with open(argv[0]) as fh:
        doc = json.load(fh)
    brief = None
    if "--brief" in argv:
        with open(argv[argv.index("--brief") + 1]) as fh:
            brief = json.load(fh)
    findings = check_map(doc, brief)
    for f in findings:
        print("%s %s %s" % (f["code"], f["path"], f["message"]))
    print("%d finding(s)" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
