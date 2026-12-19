#!/usr/bin/env python3
"""Run the deterministic contract and Context Keeper evaluation cases.

Standard library only (Python 3.9+). From the repository root:

    python3 evaluations/contracts/run_contract_evals.py           # summary
    python3 evaluations/contracts/run_contract_evals.py -v        # every case
    python3 evaluations/contracts/run_contract_evals.py CT08 CK05 # chosen cases

Exit code 0 when every selected case passes.
"""
import copy
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "contracts", "tools"))
import validate  # noqa: E402
import context_keeper  # noqa: E402
import backlog_change  # noqa: E402
import strategist_check  # noqa: E402
import epic_map_check  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "evaluations", "model_runs"))
import run_model_cases  # noqa: E402


def get_path(obj, dotted):
    for part in dotted.split("."):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


def run_validate(case):
    if case["tool"] == "validate_set":
        reports = validate.validate_set(case["input"])
    else:
        reports = [validate.validate_item(it) for it in case["input"]]
    got = sorted(f["code"] for r in reports for f in r["findings"])
    want = sorted(case["expect_codes"])
    return got == want, "expected %s, got %s" % (want or "no findings", got or "no findings")


def run_keeper(case):
    exp = case["expect"]
    brief = case["brief"]
    original = copy.deepcopy(brief)
    current, err = brief, None
    for delta in case["deltas"]:
        current, err = context_keeper.apply(current, delta)
        if err:
            break
    if "error" in exp:
        if not err or err["code"] != exp["error"]:
            return False, "expected %s, got %s" % (exp["error"], err["code"] if err else "success")
        if exp.get("brief_unchanged") and brief != original:
            return False, "input brief was modified"
        return True, "rejected with %s" % err["code"]
    if err:
        return False, "unexpected %s: %s" % (err["code"], err["message"])
    if current["version"] != exp["version"]:
        return False, "version %s, expected %s" % (current["version"], exp["version"])
    for path, value in exp.get("equals", []):
        try:
            actual = get_path(current, path)
        except (KeyError, IndexError):
            return False, "%s missing" % path
        if actual != value:
            return False, "%s is %r, expected %r" % (path, actual, value)
    if "envelope_since" in exp:
        env = context_keeper.envelope(current, exp["envelope_since"])
        if env["changed"] != exp["envelope_changed"] or env["version"] != current["version"]:
            return False, "envelope %r" % env
        stale = dict(env, version=exp["stale_envelope_version"])
        chk = context_keeper.check_envelope(current, stale)
        if not chk or chk["code"] != "VERSION_MISMATCH":
            return False, "stale envelope not detected"
    if "diff_only" in exp:
        diffs = context_keeper.compare(original, current)
        stray = [d for d in diffs if not any(d.startswith(p) for p in exp["diff_only"])]
        if stray:
            return False, "unexpected changes: %s" % stray
    return True, "v%d as expected" % current["version"]


def run_backlog(case, keeper_brief):
    exp = case["expect"]
    backlog = case["backlog"]
    original = copy.deepcopy(backlog)
    result = backlog_change.apply(case["change"], backlog, case.get("backend_failures", []))
    if backlog != original:
        return False, "input backlog was modified"
    if "error" in exp:
        codes = [e["code"] for e in result["errors"]]
        if exp["error"] not in codes:
            return False, "expected %s, got %s" % (exp["error"], codes or result["change"].get("status"))
        if exp.get("backlog_unchanged") and result["backlog"] != original:
            return False, "backlog changed despite the error"
        return True, "refused with %s" % exp["error"]
    if result["errors"]:
        return False, "unexpected errors %s" % result["errors"]
    if result["change"]["status"] != exp["status"]:
        return False, "status %s, expected %s" % (result["change"]["status"], exp["status"])
    view = dict(result["backlog"], items_by_id={it["id"]: it for it in result["backlog"]["items"]})
    for path, value in exp.get("equals", []):
        try:
            node = view
            for part in path.split(".") if not path.startswith("items_by_id.") else ["items_by_id", path.split(".")[1]] + path.split(".")[2:]:
                node = node[int(part)] if isinstance(node, list) else node[part]
        except (KeyError, IndexError, ValueError):
            return False, "%s missing" % path
        if node != value:
            return False, "%s is %r, expected %r" % (path, node, value)
    if "outcomes" in exp and [r["outcome"] for r in result["change"]["results"]] != exp["outcomes"]:
        return False, "outcomes %s" % [r["outcome"] for r in result["change"]["results"]]
    if exp.get("audit_approved_by") and result["audit"]["approved_by"] != exp["audit_approved_by"]:
        return False, "audit approver %s" % result["audit"]["approved_by"]
    if exp.get("keeper_records"):
        delta = backlog_change.keeper_delta(result, keeper_brief["context_id"], keeper_brief["version"])
        new, err = context_keeper.apply(keeper_brief, delta)
        if err:
            return False, "Context Keeper refused the record: %s" % err["message"]
        if not any(line.startswith(case["change"]["change_id"]) for line in new["history"][-1]["changed"]):
            return False, "change not in brief history"
    return True, "%s as expected" % result["change"]["status"]


def run_strategist(case):
    findings = strategist_check.check_output(case["output"], case.get("brief"), case.get("backlog"))
    got = sorted(f["code"] for f in findings)
    want = sorted(case["expect_codes"])
    detail = "expected %s, got %s" % (want or "no findings", got or "no findings")
    if got != want and findings:
        detail += " (%s)" % "; ".join("%s %s" % (f["path"], f["message"]) for f in findings)
    return got == want, detail


def run_epic_map(case):
    findings = epic_map_check.check_map(case["map"], case.get("brief"))
    got = sorted(f["code"] for f in findings)
    want = sorted(case["expect_codes"])
    detail = "expected %s, got %s" % (want or "no findings", got or "no findings")
    if got != want and findings:
        detail += " (%s)" % "; ".join("%s %s" % (f["path"], f["message"]) for f in findings)
    return got == want, detail


def run_model_harness(case):
    """Checks on the model-run harness: prompt assembly and grading rules."""
    if case["check"] == "prompt":
        cases = run_model_cases.load_cases()
        _system, user, files = run_model_cases.build_prompt(cases[case["case"]])
        if user != cases[case["case"]]["input"]:
            return False, "user turn is not the case input alone"
        if any("_parked" in f for f in files):
            return False, "parked file loaded: %s" % files
        if files[: len(case["starts_with"])] != case["starts_with"]:
            return False, "instruction order %s" % files
        if files[-len(case["ends_with"]):] != case["ends_with"]:
            return False, "agent files %s" % files
        return True, "%d files in AGENTS.md order" % len(files)
    sheet = run_model_cases.grade_sheet(case["model_case"], "RUN", "test", "p", run_model_cases.sha256(case["output"]))
    for row, verdict in zip(sheet["rows"], case["verdicts"]):
        row["verdict"] = verdict
    sheet["grader"] = case.get("grader")
    output = case["output"] + case.get("tamper", "")
    status, reason = run_model_cases.evaluate_sheet(sheet, output)
    return status == case["expect_status"], "%s (%s), expected %s" % (status, reason, case["expect_status"])


def iter_md(paths):
    for rel in paths:
        full = os.path.join(ROOT, rel)
        if os.path.isfile(full):
            yield rel, full
        for base, _dirs, files in os.walk(full):
            for name in sorted(files):
                if name.endswith(".md"):
                    path = os.path.join(base, name)
                    yield os.path.relpath(path, ROOT), path


def run_repo_check(case):
    """Structural checks on the instruction files themselves."""
    problems = []
    forbid = case.get("forbid")
    if forbid:
        rx = re.compile(forbid["pattern"], re.M)
        for rel, full in iter_md(forbid["paths"]):
            with open(full) as fh:
                if rx.search(fh.read()):
                    problems.append("%s matches %s" % (rel, forbid["pattern"]))
    for rel, needle in case.get("require", []):
        full = os.path.join(ROOT, rel)
        if not os.path.isfile(full):
            problems.append("%s missing" % rel)
            continue
        with open(full) as fh:
            if needle not in fh.read():
                problems.append("%s lacks %r" % (rel, needle))
    return not problems, "; ".join(problems) or "structure as expected"


def main(argv):
    verbose = "-v" in argv
    wanted = [a for a in argv if a != "-v"]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases.json")) as fh:
        cases = json.load(fh)["cases"]
    if wanted:
        cases = [c for c in cases if c["id"] in wanted]
    all_cases = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases.json")))["cases"]
    keeper_brief = next(c["brief"] for c in all_cases if c["id"] == "CK01")
    failed = 0
    for case in cases:
        if case["tool"] == "repo_check":
            runner = run_repo_check
        elif case["tool"] == "strategist_check":
            runner = run_strategist
        elif case["tool"] == "epic_map_check":
            runner = run_epic_map
        elif case["tool"] == "model_harness":
            runner = run_model_harness
        elif case["tool"] == "backlog_apply":
            runner = lambda c: run_backlog(c, keeper_brief)  # noqa: E731
        elif case["tool"].startswith("keeper"):
            runner = run_keeper
        else:
            runner = run_validate
        ok, detail = runner(case)
        failed += 0 if ok else 1
        if verbose or not ok:
            print("%s %s [%s] %s: %s" % ("PASS" if ok else "FAIL", case["id"], case["items"], case["description"], detail))
    print("%d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
