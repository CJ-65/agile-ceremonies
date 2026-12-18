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
    failed = 0
    for case in cases:
        if case["tool"] == "repo_check":
            runner = run_repo_check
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
