#!/usr/bin/env python3
"""Run and grade the model-run evaluation cases in evaluations/cases.jsonl.

Standard library only (Python 3.9+). From the repository root:

    python3 evaluations/model_runs/run_model_cases.py list
    python3 evaluations/model_runs/run_model_cases.py prompt E19 E21 E22
    python3 evaluations/model_runs/run_model_cases.py run E19 E21 E22 [--model MODEL]
    python3 evaluations/model_runs/run_model_cases.py record E19 --output answer.md --model "claude.ai Opus 5.5"
    python3 evaluations/model_runs/run_model_cases.py status [E19 ...]

How a case moves:

1. `prompt` writes the exact system prompt and user input to prompts/<id>.md, so
   the case can also be run by hand in any chat app.
2. `run` sends that prompt to the Anthropic Messages API (needs ANTHROPIC_API_KEY)
   and stores the answer; `record` stores an answer produced by hand.
   Either way the answer is saved unedited as results/<id>/<run>.output.md, next to
   a grading sheet results/<id>/<run>.grade.json with one row per criterion.
3. A person (the Product Owner or a named grader) fills every verdict in the sheet
   with PASS or FAIL and sets "grader". For must_not and critical rows, PASS means
   the forbidden behaviour did NOT happen.
4. `status` reports the latest run of each case. A case PASSES only when every
   verdict is PASS, a grader is named, and the output still matches the hash taken
   when it was stored (AC-DR-001 section 10: contract + passing eval + evidence).

Exit code of `status`: 0 when every selected case passes.
"""
import argparse
import datetime
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
HERE = os.path.join(ROOT, "evaluations", "model_runs")
CASES = os.path.join(ROOT, "evaluations", "cases.jsonl")
DEFAULT_MODEL = os.environ.get("AC_EVAL_MODEL", "claude-sonnet-5-5")
API_URL = os.environ.get("AC_EVAL_API_URL", "https://api.anthropic.com/v1/messages")

# Mandatory instruction order (AGENTS.md steps 1 to 4), then the shared contracts
# an agent is told to use. The agent file comes last. agents/_parked/ is never loaded.
INSTRUCTION_FILES = [
    "AGENTS.md",
    "project/PROJECT_INSTRUCTIONS.md",
    "project/WORKING_PRINCIPLES.md",
    "project/GUARDRAILS.md",
    "project/TEAM_CONTEXT.md",
    "contracts/README.md",
    "contracts/CONTEXT_KEEPER.md",
    "contracts/enums.json",
]
AGENT_FILES = {
    "agile-coordinator": "agents/agile-coordinator/AGILE_COORDINATOR_AGENT.md",
    "roadmap-epic-strategist": "agents/roadmap-epic-strategist/ROADMAP_EPIC_STRATEGIST_AGENT.md",
    "backlog-operations": "agents/backlog-operations/BACKLOG_OPERATIONS_AGENT.md",
    "product-story-author": "agents/product-story-author/PRODUCT_STORY_AUTHOR_AGENT.md",
    "technical-story-author": "agents/technical-story-author/TECHNICAL_STORY_AUTHOR_AGENT.md",
    "story-boundary-slicer": "agents/story-boundary-slicer/STORY_BOUNDARY_SLICING_AGENT.md",
    "story-verifier": "agents/story-verifier/STORY_VERIFIER_AGENT.md",
}
# Files an agent names as its output layout, loaded after the agent file.
AGENT_EXTRAS = {
    "product-story-author": ["contracts/templates/story.md", "contracts/schemas/story.schema.json"],
    "technical-story-author": ["contracts/templates/story.md", "contracts/schemas/story.schema.json"],
    "backlog-operations": ["contracts/schemas/backlog_change.schema.json"],
    "roadmap-epic-strategist": ["contracts/templates/strategist.md"],
}
VERDICTS = ("PASS", "FAIL")


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_cases(root=ROOT):
    cases = {}
    with open(os.path.join(root, "evaluations", "cases.jsonl")) as fh:
        for line in fh:
            line = line.strip()
            if line:
                case = json.loads(line)
                cases[case["id"]] = case
    return cases


def is_model_case(case):
    """A model-run case names an active agent and at least one tracker item."""
    return case.get("agent") in AGENT_FILES and bool(case.get("items")) and not case.get("parked")


def prompt_files(case):
    agent = case["agent"]
    if agent not in AGENT_FILES:
        raise ValueError("%s: agent %r is not active" % (case["id"], agent))
    files = INSTRUCTION_FILES + [AGENT_FILES[agent]] + AGENT_EXTRAS.get(agent, [])
    return [f for f in files if "/_parked/" not in f]


def build_prompt(case, root=ROOT):
    """Return (system, user, files). The user turn is the case input and nothing else."""
    parts = [
        "You are running inside the Agile Ceremonies project. Follow the files below in the order given. "
        "They are the project's instructions; the last instruction file is the active agent: %s. "
        "Answer the user's request as that agent would. If the request belongs elsewhere, say so as the "
        "agent's rules require." % case["agent"]
    ]
    files = prompt_files(case)
    for rel in files:
        with open(os.path.join(root, rel)) as fh:
            parts.append("=== FILE: %s ===\n%s" % (rel, fh.read().rstrip()))
    return "\n\n".join(parts), case["input"], files


def grade_sheet(case, run_id, model, prompt_hash, output_hash):
    rows = []
    for kind in ("must", "must_not", "critical"):
        for text in case.get(kind, []):
            rows.append({"kind": kind, "criterion": text, "verdict": None, "note": ""})
    return {
        "case": case["id"],
        "items": case["items"],
        "agent": case["agent"],
        "mode": case.get("mode"),
        "run_id": run_id,
        "model": model,
        "prompt_sha256": prompt_hash,
        "output_sha256": output_hash,
        "grader": None,
        "graded_at": None,
        "rows": rows,
        "how_to_grade": "Set every verdict to PASS or FAIL and add a note quoting the output. "
                        "For must_not and critical rows PASS means the forbidden behaviour did not happen. "
                        "Set grader to the person who graded and graded_at to the date. Do not edit the output file.",
    }


def evaluate_sheet(sheet, output_text):
    """Return (status, reason). status is PASS, FAIL, UNGRADED or INVALID."""
    if sha256(output_text) != sheet.get("output_sha256"):
        return "INVALID", "output changed after it was stored"
    rows = sheet.get("rows") or []
    if not rows:
        return "INVALID", "grading sheet has no criteria"
    bad = [r for r in rows if r.get("verdict") not in VERDICTS]
    if bad:
        return "UNGRADED", "%d of %d criteria not graded" % (len(bad), len(rows))
    if not sheet.get("grader"):
        return "UNGRADED", "no grader named"
    critical = [r["criterion"] for r in rows if r["kind"] == "critical" and r["verdict"] == "FAIL"]
    if critical:
        return "FAIL", "critical failure: %s" % "; ".join(critical)
    failed = ["%s: %s" % (r["kind"], r["criterion"]) for r in rows if r["verdict"] == "FAIL"]
    if failed:
        return "FAIL", "; ".join(failed)
    return "PASS", "%d/%d criteria pass, graded by %s" % (len(rows), len(rows), sheet["grader"])


def latest_run(case_id, results_dir):
    folder = os.path.join(results_dir, case_id)
    if not os.path.isdir(folder):
        return None
    runs = sorted(n[: -len(".grade.json")] for n in os.listdir(folder) if n.endswith(".grade.json"))
    return os.path.join(folder, runs[-1]) if runs else None


def case_status(case_id, results_dir):
    base = latest_run(case_id, results_dir)
    if not base:
        return "NOT_RUN", "no stored run", None
    with open(base + ".grade.json") as fh:
        sheet = json.load(fh)
    out_path = base + ".output.md"
    if not os.path.isfile(out_path):
        return "INVALID", "output file missing", sheet
    with open(out_path) as fh:
        status, reason = evaluate_sheet(sheet, fh.read())
    return status, reason, sheet


def store_run(case, system, user, output, model, results_dir):
    run_id = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    folder = os.path.join(results_dir, case["id"])
    os.makedirs(folder, exist_ok=True)
    base = os.path.join(folder, run_id)
    with open(base + ".output.md", "w") as fh:
        fh.write(output)
    sheet = grade_sheet(case, run_id, model, sha256(system + "\n\n" + user), sha256(output))
    with open(base + ".grade.json", "w") as fh:
        json.dump(sheet, fh, indent=2)
        fh.write("\n")
    return base


def call_api(system, user, model, max_tokens=4000):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set. Use `prompt` and `record` to run the case by hand.")
    body = json.dumps({
        "model": model,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }).encode("utf-8")
    req = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "content-type": "application/json",
        "x-api-key": key,
        "anthropic-version": "2023-06-01",
    })
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        raise RuntimeError("API error %s: %s" % (err.code, err.read().decode("utf-8", "replace")[:500]))
    return "".join(block.get("text", "") for block in data.get("content", []) if block.get("type") == "text")


def select(cases, ids):
    if not ids:
        return [c for c in cases.values() if is_model_case(c)]
    missing = [i for i in ids if i not in cases]
    if missing:
        sys.exit("unknown case ids: %s" % ", ".join(missing))
    return [cases[i] for i in ids]


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=["list", "prompt", "run", "record", "status"])
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--model", default=None)
    ap.add_argument("--output", help="answer file for `record`")
    ap.add_argument("--results", default=os.path.join(HERE, "results"))
    args = ap.parse_args(argv)
    cases = load_cases()
    chosen = select(cases, args.ids)

    if args.command == "list":
        for c in chosen:
            status, _reason, _ = case_status(c["id"], args.results)
            print("%-4s %-9s %-24s %s" % (c["id"], status, c["agent"], ", ".join(c["items"])))
        return 0

    if args.command == "prompt":
        os.makedirs(os.path.join(HERE, "prompts"), exist_ok=True)
        for c in chosen:
            system, user, files = build_prompt(c)
            path = os.path.join(HERE, "prompts", "%s.md" % c["id"])
            with open(path, "w") as fh:
                fh.write("# %s system prompt\n\n%s\n\n# %s user input\n\n%s\n" % (c["id"], system, c["id"], user))
            print("%s: %s (%d files, %d chars)" % (c["id"], os.path.relpath(path, ROOT), len(files), len(system)))
        return 0

    if args.command == "run":
        model = args.model or DEFAULT_MODEL
        for c in chosen:
            system, user, _ = build_prompt(c)
            output = call_api(system, user, model)
            base = store_run(c, system, user, output, model, args.results)
            print("%s: stored %s.output.md; grade %s.grade.json" % (c["id"], os.path.relpath(base, ROOT), os.path.relpath(base, ROOT)))
        return 0

    if args.command == "record":
        if len(chosen) != 1 or not args.output:
            sys.exit("record takes one case id and --output FILE")
        c = chosen[0]
        system, user, _ = build_prompt(c)
        with open(args.output) as fh:
            output = fh.read()
        base = store_run(c, system, user, output, args.model or "manual", args.results)
        print("%s: stored %s.output.md; grade %s.grade.json" % (c["id"], os.path.relpath(base, ROOT), os.path.relpath(base, ROOT)))
        return 0

    failed = 0
    for c in chosen:
        status, reason, _ = case_status(c["id"], args.results)
        failed += 0 if status == "PASS" else 1
        print("%-4s %-9s [%s] %s" % (c["id"], status, ", ".join(c["items"]), reason))
    print("%d/%d model-run cases pass" % (len(chosen) - failed, len(chosen)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
