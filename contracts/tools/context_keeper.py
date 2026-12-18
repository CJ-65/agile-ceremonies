#!/usr/bin/env python3
"""Context Keeper: a deterministic state reducer for Context Briefs.

Not an agent and not an LLM. It records, retrieves, versions and compares
state. It never infers intent, priority or approval (AC-DR-001 3.1, rule 11).

    apply(brief, delta)        -> (new_brief, None) or (None, error)
    envelope(brief, since)     -> what to pass between agents: id, version, delta
    compare(old, new)          -> list of field-level differences

The rules are in contracts/CONTEXT_KEEPER.md. Standard library only.

CLI:
    python3 contracts/tools/context_keeper.py apply BRIEF.json DELTA.json
    python3 contracts/tools/context_keeper.py envelope BRIEF.json SINCE_VERSION
    python3 contracts/tools/context_keeper.py compare OLD.json NEW.json
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import contract_errors  # noqa: E402

# Names that are agents, not people. A decision or approval attributed to one
# of these is rejected: agents recommend, people decide (AC-DR-001 section 6).
AGENT_NAMES = {
    "agile-coordinator", "roadmap-epic-strategist", "product-story-author",
    "technical-story-author", "story-boundary-slicer", "story-verifier",
    "backlog-operations", "scrum-operations", "context-keeper",
}

# Operations an agent may record from observation, without approval.
OBSERVABLE_OPS = {"ADD_ASSUMPTION", "ADD_QUESTION", "ADD_DEPENDENCY"}
# Everything else records or changes a decision and needs a named human.
APPROVAL_OPS = {"ADD_DECISION", "SUPERSEDE_DECISION", "RESOLVE_ASSUMPTION",
                "ANSWER_QUESTION", "REMOVE_DEPENDENCY", "SET_HORIZON", "SET_STATUS",
                "RECORD_CHANGE"}


def error(code, message):
    return {"code": code, "message": message}


def is_agent(name):
    return (name or "").strip().lower() in AGENT_NAMES


def _find(items, item_id):
    for item in items:
        if item.get("id") == item_id:
            return item
    return None


def apply(brief, delta):
    """Apply one delta atomically. Returns (new_brief, None) or (None, error)."""
    bad = contract_errors(brief, "CONTEXT_BRIEF")
    if bad:
        return None, error("CONTRACT_INVALID", "brief: %s %s" % bad[0])
    bad = contract_errors(delta, "CONTEXT_DELTA")
    if bad:
        return None, error("CONTRACT_INVALID", "delta: %s %s" % bad[0])
    if delta["context_id"] != brief["context_id"]:
        return None, error("CONTRACT_INVALID", "delta is for %s, brief is %s" % (delta["context_id"], brief["context_id"]))
    if brief["status"] != "ACTIVE" and any(c["op"] != "SET_STATUS" for c in delta["changes"]):
        return None, error("CONTRACT_INVALID", "brief is %s; only SET_STATUS may change it" % brief["status"])
    if delta["base_version"] != brief["version"]:
        return None, error("VERSION_MISMATCH",
                           "delta is based on v%d but the brief is v%d; reload the full brief and re-propose"
                           % (delta["base_version"], brief["version"]))

    approver = delta.get("approved_by")
    needs_approval = [c["op"] for c in delta["changes"] if c["op"] in APPROVAL_OPS]
    if needs_approval:
        if delta["kind"] != "APPROVED" or not approver:
            return None, error("APPROVAL_REQUIRED",
                               "%s need a named human approver; agents may only propose them" % ", ".join(sorted(set(needs_approval))))
        if is_agent(approver):
            return None, error("APPROVAL_REQUIRED", "%s is an agent; approval must come from a person" % approver)
    if delta["kind"] == "APPROVED" and (not approver or is_agent(approver)):
        return None, error("APPROVAL_REQUIRED", "kind APPROVED needs approved_by naming a person")

    new = copy.deepcopy(brief)
    changed = []
    for i, change in enumerate(delta["changes"]):
        op = change["op"]
        where = "change %d (%s)" % (i, op)
        if op == "ADD_DECISION":
            dec = change.get("decision")
            if not dec:
                return None, error("CONTRACT_INVALID", where + ": needs decision")
            if _find(new["decisions"], dec["id"]):
                return None, error("DECISION_OVERWRITE_REJECTED",
                                   "%s already exists; use SUPERSEDE_DECISION with approval" % dec["id"])
            if is_agent(dec["decided_by"]):
                return None, error("APPROVAL_REQUIRED", "%s: decided_by is an agent" % dec["id"])
            new["decisions"].append(dec)
            changed.append("decision %s added" % dec["id"])
        elif op == "SUPERSEDE_DECISION":
            dec, old_id = change.get("decision"), change.get("supersedes")
            old = _find(new["decisions"], old_id) if old_id else None
            if not dec or not old:
                return None, error("CONTRACT_INVALID", where + ": needs decision and an existing supersedes id")
            if old.get("superseded_by"):
                return None, error("DECISION_OVERWRITE_REJECTED", "%s is already superseded" % old_id)
            if _find(new["decisions"], dec["id"]):
                return None, error("DECISION_OVERWRITE_REJECTED", "%s already exists" % dec["id"])
            if is_agent(dec["decided_by"]):
                return None, error("APPROVAL_REQUIRED", "%s: decided_by is an agent" % dec["id"])
            old["superseded_by"] = dec["id"]
            new["decisions"].append(dec)
            changed.append("decision %s superseded by %s" % (old_id, dec["id"]))
        elif op == "ADD_ASSUMPTION":
            asm = change.get("assumption")
            if not asm or asm["state"] == "RESOLVED":
                return None, error("CONTRACT_INVALID", where + ": needs an ASSUMED or UNKNOWN assumption")
            if _find(new["assumptions"], asm["id"]):
                return None, error("CONTRACT_INVALID", "%s already exists" % asm["id"])
            new["assumptions"].append(asm)
            changed.append("assumption %s added" % asm["id"])
        elif op == "RESOLVE_ASSUMPTION":
            asm = _find(new["assumptions"], change.get("id"))
            if not asm or not change.get("resolution"):
                return None, error("CONTRACT_INVALID", where + ": needs an existing id and a resolution")
            asm["state"] = "RESOLVED"
            asm["resolution"] = change["resolution"]
            changed.append("assumption %s resolved" % asm["id"])
        elif op == "ADD_QUESTION":
            q = change.get("question") or {}
            if not q.get("id", "").startswith("Q-") or not q.get("text"):
                return None, error("CONTRACT_INVALID", where + ": needs question {id: Q-n, text}")
            if _find(new["open_questions"], q["id"]):
                return None, error("CONTRACT_INVALID", "%s already exists" % q["id"])
            new["open_questions"].append({k: v for k, v in q.items() if k in ("id", "text", "owner")})
            changed.append("question %s added" % q["id"])
        elif op == "ANSWER_QUESTION":
            q = _find(new["open_questions"], change.get("id"))
            if not q or not change.get("answer"):
                return None, error("CONTRACT_INVALID", where + ": needs an existing id and an answer")
            q["answer"] = change["answer"]
            q["answered_by"] = approver
            changed.append("question %s answered" % q["id"])
        elif op == "ADD_DEPENDENCY":
            dep = change.get("dependency") or {}
            if not dep.get("id", "").startswith("DEP-") or not dep.get("from") or not dep.get("to"):
                return None, error("CONTRACT_INVALID", where + ": needs dependency {id: DEP-n, from, to}")
            if _find(new["dependencies"], dep["id"]):
                return None, error("CONTRACT_INVALID", "%s already exists" % dep["id"])
            new["dependencies"].append({k: v for k, v in dep.items() if k in ("id", "from", "to", "note")})
            changed.append("dependency %s added" % dep["id"])
        elif op == "REMOVE_DEPENDENCY":
            dep = _find(new["dependencies"], change.get("id"))
            if not dep:
                return None, error("CONTRACT_INVALID", where + ": unknown dependency id")
            new["dependencies"].remove(dep)
            changed.append("dependency %s removed" % dep["id"])
        elif op == "SET_HORIZON":
            if not change.get("horizon"):
                return None, error("CONTRACT_INVALID", where + ": needs horizon")
            new["roadmap_horizon"] = dict(change["horizon"], decided_by=approver)
            changed.append("horizon set to %s (%s confidence)" % (change["horizon"]["value"], change["horizon"]["confidence"]))
        elif op == "RECORD_CHANGE":
            chg = change.get("change") or {}
            if not chg.get("change_id") or not chg.get("summary"):
                return None, error("CONTRACT_INVALID", where + ": needs change {change_id, status, summary}")
            changed.append("%s %s" % (chg["change_id"], chg.get("status", "APPLIED")))
            changed.extend("%s: %s" % (chg["change_id"], line) for line in chg["summary"])
        elif op == "SET_STATUS":
            if not change.get("status"):
                return None, error("CONTRACT_INVALID", where + ": needs status")
            new["status"] = change["status"]
            changed.append("status set to %s" % change["status"])

    new["version"] = brief["version"] + 1
    entry = {"version": new["version"], "changed": changed, "by": delta["proposed_by"]}
    if approver:
        entry["approved_by"] = approver
    if delta.get("at"):
        entry["at"] = delta["at"]
    new["history"].append(entry)

    bad = contract_errors(new, "CONTEXT_BRIEF")
    if bad:
        return None, error("CONTRACT_INVALID", "result: %s %s" % bad[0])
    return new, None


def envelope(brief, since_version):
    """The handoff between agents: id, version and the delta since a version."""
    changed = []
    for entry in brief["history"]:
        if entry["version"] > since_version:
            changed.extend(entry["changed"])
    return {"context_id": brief["context_id"], "version": brief["version"], "changed": changed}


def check_envelope(brief, env):
    """An agent holding an envelope must reload when versions differ."""
    if env["context_id"] != brief["context_id"] or env["version"] != brief["version"]:
        return error("VERSION_MISMATCH", "envelope is %s v%d, current is %s v%d; reload the full brief"
                     % (env["context_id"], env["version"], brief["context_id"], brief["version"]))
    return None


def compare(old, new, path="$"):
    diffs = []
    if isinstance(old, dict) and isinstance(new, dict):
        for key in sorted(set(old) | set(new)):
            if key not in new:
                diffs.append("%s.%s removed" % (path, key))
            elif key not in old:
                diffs.append("%s.%s added" % (path, key))
            else:
                diffs.extend(compare(old[key], new[key], "%s.%s" % (path, key)))
    elif isinstance(old, list) and isinstance(new, list) and all(isinstance(x, dict) and "id" in x for x in old + new):
        old_ids = {x["id"]: x for x in old}
        new_ids = {x["id"]: x for x in new}
        for item_id in sorted(set(old_ids) | set(new_ids)):
            if item_id not in new_ids:
                diffs.append("%s[%s] removed" % (path, item_id))
            elif item_id not in old_ids:
                diffs.append("%s[%s] added" % (path, item_id))
            else:
                diffs.extend(compare(old_ids[item_id], new_ids[item_id], "%s[%s]" % (path, item_id)))
    elif old != new:
        diffs.append("%s changed" % path)
    return diffs


def _load(path):
    with open(path) as fh:
        return json.load(fh)


def main(argv):
    if len(argv) == 3 and argv[0] == "apply":
        new, err = apply(_load(argv[1]), _load(argv[2]))
        print(json.dumps(err or new, indent=2))
        return 1 if err else 0
    if len(argv) == 3 and argv[0] == "envelope":
        print(json.dumps(envelope(_load(argv[1]), int(argv[2])), indent=2))
        return 0
    if len(argv) == 3 and argv[0] == "compare":
        print("\n".join(compare(_load(argv[1]), _load(argv[2]))) or "no differences")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
