#!/usr/bin/env python3
"""Backlog change protocol: the checks and reference executor for Backlog Operations.

Standard library only (Python 3.9+). The five steps (agents/backlog-operations):

    1. Identify   read the targets and record their current values ("from")
    2. Show       preview(change, backlog) -> the exact before and after
    3. Approve    a named person approves the listed op ids
    4. Apply      check(change, backlog) must return no errors, then apply()
    5. Report     per-operation results, an audit record and a Context Keeper delta

The executor here works on a JSON backlog file so the protocol can be tested
without a live tool. When Backlog Operations uses a real tool (Jira, a board),
it runs check() on an export first and reports results in the same shape.

A backlog file is {"order": [item ids, top first], "items": [contract items]}.

CLI:
    python3 contracts/tools/backlog_change.py preview CHANGE.json BACKLOG.json
    python3 contracts/tools/backlog_change.py check   CHANGE.json BACKLOG.json
    python3 contracts/tools/backlog_change.py apply   CHANGE.json BACKLOG.json
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import contract_errors, validate_item, validate_set  # noqa: E402
from context_keeper import is_agent  # noqa: E402

PROTECTED_FIELDS = {"id", "type"}
_MISSING = object()


def error(code, message, op_id=None):
    out = {"code": code, "message": message}
    if op_id:
        out["op_id"] = op_id
    return out


def _index(backlog):
    return {it["id"]: it for it in backlog["items"]}


def _get(item, dotted):
    node = item
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return _MISSING
        node = node[part]
    return node


def _set(item, dotted, value):
    parts = dotted.split(".")
    node = item
    for part in parts[:-1]:
        node = node.setdefault(part, {})
    node[parts[-1]] = value


def _current(op, backlog):
    """The value an operation's `from` must match."""
    items = _index(backlog)
    target = items.get(op["target"])
    if op["op"] == "UPDATE_FIELD":
        return _get(target, op["field"]) if target else _MISSING
    if op["op"] == "RERANK":
        return backlog["order"].index(op["target"]) + 1 if op["target"] in backlog["order"] else _MISSING
    if op["op"] in ("MERGE", "DELETE"):
        return target.get("status") if target else _MISSING
    return _MISSING


def _apply_op(op, backlog):
    """Apply one operation in place. Returns None or an error message."""
    items = _index(backlog)
    kind, target_id = op["op"], op["target"]
    if kind == "CREATE":
        if target_id in items:
            return "%s already exists" % target_id
        item = copy.deepcopy(op.get("item") or {})
        if item.get("id") != target_id:
            return "CREATE item id must equal target"
        backlog["items"].append(item)
        backlog["order"].append(target_id)
        return None
    if target_id not in items:
        return "%s does not exist" % target_id
    target = items[target_id]
    if kind == "UPDATE_FIELD":
        field = op.get("field") or ""
        if not field or field.split(".")[0] in PROTECTED_FIELDS:
            return "field %r cannot be changed" % field
        _set(target, field, copy.deepcopy(op.get("to")))
    elif kind == "RERANK":
        pos = op.get("to")
        if not isinstance(pos, int) or not 1 <= pos <= len(backlog["order"]):
            return "position must be 1 to %d" % len(backlog["order"])
        backlog["order"].remove(target_id)
        backlog["order"].insert(pos - 1, target_id)
    elif kind == "MERGE":
        into = op.get("into")
        if not into or into == target_id or into not in items:
            return "MERGE needs an existing `into` item other than the target"
        target["status"] = "CANCELLED"
        if target_id in backlog["order"]:
            backlog["order"].remove(target_id)
    elif kind == "DELETE":
        backlog["items"].remove(target)
        if target_id in backlog["order"]:
            backlog["order"].remove(target_id)
    return None


def _findings_by_item(backlog):
    out = {}
    for report in validate_set(backlog["items"]):
        out[report["id"]] = {(f["code"], f["path"]) for f in report["findings"]}
    return out


def preview(change, backlog):
    """Step 2: what each operation would change, as plain lines."""
    lines = []
    for op in change["operations"]:
        cur = _current(op, backlog)
        cur = "(missing)" if cur is _MISSING else json.dumps(cur)
        if op["op"] == "UPDATE_FIELD":
            lines.append("%s %s.%s: %s -> %s" % (op["op_id"], op["target"], op.get("field"), cur, json.dumps(op.get("to"))))
        elif op["op"] == "RERANK":
            lines.append("%s %s position: %s -> %s" % (op["op_id"], op["target"], cur, op.get("to")))
        elif op["op"] == "MERGE":
            lines.append("%s merge %s into %s (%s becomes CANCELLED)" % (op["op_id"], op["target"], op.get("into"), op["target"]))
        elif op["op"] == "DELETE":
            lines.append("%s delete %s (now %s)" % (op["op_id"], op["target"], cur))
        else:
            lines.append("%s create %s: %s" % (op["op_id"], op["target"], (op.get("item") or {}).get("title", "")))
    return lines


def check(change, backlog):
    """Steps 3 and 4 gate. Returns a list of errors; empty means safe to apply."""
    bad = contract_errors(change, "BACKLOG_CHANGE")
    if bad:
        return [error("CONTRACT_INVALID", "change: %s %s" % bad[0])]
    if change["status"] != "APPROVED":
        return [error("APPROVAL_REQUIRED", "status is %s; only an APPROVED change can be applied" % change["status"])]
    approval = change.get("approval")
    if not approval:
        return [error("APPROVAL_REQUIRED", "no approval recorded")]
    if is_agent(approval["approved_by"]):
        return [error("APPROVAL_REQUIRED", "%s is an agent; a recommendation is not approval" % approval["approved_by"])]
    errors = []
    op_ids = [op["op_id"] for op in change["operations"]]
    if len(set(op_ids)) != len(op_ids):
        errors.append(error("CONTRACT_INVALID", "operation ids repeat"))
    for op_id in op_ids:
        if op_id not in approval["op_ids"]:
            errors.append(error("APPROVAL_REQUIRED", "%s was not approved; apply only what was approved" % op_id, op_id))
    items = _index(backlog)
    for op in change["operations"]:
        if op["op"] == "CREATE":
            item_errors = validate_item(op.get("item") or {})["findings"]
            if item_errors:
                errors.append(error("CHANGE_BREAKS_CONTRACT", "new item: %s" % item_errors[0]["message"], op["op_id"]))
            continue
        if op["target"] not in items:
            errors.append(error("CONTRACT_INVALID", "%s does not exist" % op["target"], op["op_id"]))
            continue
        if "from" not in op:
            errors.append(error("CONTRACT_INVALID", "`from` must record the value seen when proposing", op["op_id"]))
            continue
        cur = _current(op, backlog)
        if cur is _MISSING or cur != op["from"]:
            errors.append(error("STALE_STATE", "%s is now %s, not %s; re-read and re-propose"
                                % (op["target"], "(missing)" if cur is _MISSING else json.dumps(cur), json.dumps(op["from"])), op["op_id"]))
    if errors:
        return errors
    # Dry run: the change must not introduce contract or Ready-rule findings.
    before = _findings_by_item(backlog)
    trial = copy.deepcopy(backlog)
    for op in change["operations"]:
        msg = _apply_op(op, trial)
        if msg:
            return [error("CONTRACT_INVALID", msg, op["op_id"])]
    after = _findings_by_item(trial)
    for item_id, found in sorted(after.items()):
        new = found - before.get(item_id, set())
        for code, path in sorted(new):
            errors.append(error("CHANGE_BREAKS_CONTRACT", "%s would gain %s at %s" % (item_id, code, path)))
    return errors


def apply(change, backlog, backend_failures=()):
    """Step 4 and 5. Returns a result dict; never retries.

    backend_failures lists op ids that the backing tool rejects, so partial
    failure can be tested. The first failure stops the run; later operations
    are SKIPPED and reported, and nothing is rolled back without new approval.
    """
    errors = check(change, backlog)
    if errors:
        return {"applied": False, "errors": errors, "backlog": backlog, "change": change}
    new_backlog = copy.deepcopy(backlog)
    done = copy.deepcopy(change)
    results, stopped = [], False
    for op in change["operations"]:
        if stopped:
            results.append({"op_id": op["op_id"], "outcome": "SKIPPED", "detail": "not run after an earlier failure"})
            continue
        if op["op_id"] in backend_failures:
            results.append({"op_id": op["op_id"], "outcome": "FAILED", "detail": "backend rejected the operation"})
            stopped = True
            continue
        msg = _apply_op(op, new_backlog)
        if msg:
            results.append({"op_id": op["op_id"], "outcome": "FAILED", "detail": msg})
            stopped = True
        else:
            results.append({"op_id": op["op_id"], "outcome": "APPLIED"})
    applied = [r for r in results if r["outcome"] == "APPLIED"]
    done["results"] = results
    done["status"] = "APPLIED" if len(applied) == len(results) else ("PARTIALLY_APPLIED" if applied else "FAILED")
    lines = preview(change, backlog)
    summary = [line for line, r in zip(lines, results) if r["outcome"] == "APPLIED"]
    audit = {
        "change_id": change["change_id"],
        "proposed_by": change["proposed_by"],
        "approved_by": change["approval"]["approved_by"],
        "approved_at": change["approval"]["approved_at"],
        "executed_by": "backlog-operations",
        "status": done["status"],
        "results": results,
        "applied": summary,
    }
    return {"applied": bool(applied), "errors": [], "backlog": new_backlog, "change": done, "audit": audit}


def keeper_delta(result, context_id, base_version):
    """The Context Keeper delta that records an executed change (AC-DR-001 §6)."""
    audit = result["audit"]
    return {
        "context_id": context_id,
        "base_version": base_version,
        "proposed_by": "backlog-operations",
        "kind": "APPROVED",
        "approved_by": audit["approved_by"],
        "at": audit["approved_at"],
        "changes": [{"op": "RECORD_CHANGE", "change": {
            "change_id": audit["change_id"],
            "status": audit["status"],
            "summary": audit["applied"] or ["nothing applied"],
        }}],
    }


def _load(path):
    with open(path) as fh:
        return json.load(fh)


def main(argv):
    if len(argv) == 3 and argv[0] in ("preview", "check", "apply"):
        change, backlog = _load(argv[1]), _load(argv[2])
        if argv[0] == "preview":
            print("\n".join(preview(change, backlog)))
            return 0
        if argv[0] == "check":
            errors = check(change, backlog)
            print(json.dumps(errors, indent=2) if errors else "ok: safe to apply")
            return 1 if errors else 0
        result = apply(change, backlog)
        print(json.dumps({k: v for k, v in result.items() if k != "backlog"}, indent=2))
        return 0 if result["applied"] and result["change"]["status"] == "APPLIED" else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
