#!/usr/bin/env python3
"""Validate work items against the canonical contracts.

Standard library only (Python 3.9+). Two layers:

1. Contract check: the item matches its JSON schema in contracts/schemas
   (a small JSON Schema subset: type, enum, const, pattern, minLength,
   minimum, minItems, required, properties, additionalProperties, items,
   oneOf, allOf, $ref, unevaluatedProperties).
2. Rule check: the deterministic system rules from AC-DR-001 section 8 that
   can be checked without judgement (Ready gates, dependency values,
   foundation gate, WSJF evidence, evidence labels, ADR approval).

Judgement calls (is a criterion testable, is the slice good) stay with the
Story Verifier. This tool never repairs an item; it only reports.

Usage:
    python3 contracts/tools/validate.py ITEM.json [ITEM.json ...]
    python3 contracts/tools/validate.py --set BACKLOG.json

A file holds one item (object) or a backlog set (list of items). With --set,
parent and dependency references are also checked across the set.
Exit code 0 when every item passes, 1 otherwise.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_DIR = os.path.normpath(os.path.join(HERE, "..", "schemas"))

TYPE_TO_SCHEMA = {
    "OBJECTIVE": "objective.schema.json",
    "EPIC": "epic.schema.json",
    "FEATURE": "feature.schema.json",
    "STORY": "story.schema.json",
    "SPIKE": "spike.schema.json",
    "BUG": "bug.schema.json",
    "ADR": "adr.schema.json",
    "CONTEXT_BRIEF": "context_brief.schema.json",
    "CONTEXT_DELTA": "context_delta.schema.json",
    "BACKLOG_CHANGE": "backlog_change.schema.json",
    "STRATEGIST_OUTPUT": "strategist_output.schema.json",
    "EPIC_MAP": "epic_map.schema.json",
}

_schema_cache = {}


def load_schema(name):
    if name not in _schema_cache:
        with open(os.path.join(SCHEMA_DIR, name)) as fh:
            _schema_cache[name] = json.load(fh)
    return _schema_cache[name]


def resolve_ref(ref, current_file):
    if "#" in ref:
        file_part, pointer = ref.split("#", 1)
    else:
        file_part, pointer = ref, ""
    file_name = file_part or current_file
    node = load_schema(file_name)
    for part in [p for p in pointer.split("/") if p]:
        node = node[part]
    return node, file_name


JSON_TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


def evaluated_property_names(schema, file_name):
    """Property names declared by a schema and by everything in its allOf."""
    names = set((schema.get("properties") or {}).keys())
    for sub in schema.get("allOf", []):
        if "$ref" in sub:
            sub, sub_file = resolve_ref(sub["$ref"], file_name)
        else:
            sub_file = file_name
        names |= evaluated_property_names(sub, sub_file)
    return names


def check(value, schema, file_name, path, errors):
    if "$ref" in schema:
        target, target_file = resolve_ref(schema["$ref"], file_name)
        check(value, target, target_file, path, errors)
        return

    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(JSON_TYPES[t](value) for t in types):
            errors.append((path, "expected type %s" % "/".join(types)))
            return
    if "const" in schema and value != schema["const"]:
        errors.append((path, "must be %r" % schema["const"]))
    if "enum" in schema and value not in schema["enum"]:
        errors.append((path, "must be one of %s" % ", ".join(map(str, schema["enum"]))))
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append((path, "must not be empty"))
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append((path, "does not match %s" % schema["pattern"]))
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append((path, "must be >= %s" % schema["minimum"]))
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append((path, "needs at least %d item(s)" % schema["minItems"]))
        if "items" in schema:
            for i, item in enumerate(value):
                check(item, schema["items"], file_name, "%s[%d]" % (path, i), errors)

    for sub in schema.get("allOf", []):
        check(value, sub, file_name, path, errors)

    if "oneOf" in schema:
        matches = 0
        for sub in schema["oneOf"]:
            sub_errors = []
            check(value, sub, file_name, path, sub_errors)
            if not sub_errors:
                matches += 1
        if matches != 1:
            errors.append((path, "must match exactly one allowed form (got %d)" % matches))

    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append((path + "." + key, "is required"))
        props = schema.get("properties", {})
        for key, sub in props.items():
            if key in value:
                check(value[key], sub, file_name, path + "." + key, errors)
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append((path + "." + key, "is not a contract field"))
        if schema.get("unevaluatedProperties") is False:
            allowed = evaluated_property_names(schema, file_name)
            for key in value:
                if key not in allowed:
                    errors.append((path + "." + key, "is not a contract field"))


def contract_errors(item, kind=None):
    kind = kind or (item.get("type") if isinstance(item, dict) else None)
    if kind not in TYPE_TO_SCHEMA:
        return [("$.type", "unknown item type %r" % kind)]
    errors = []
    schema_file = TYPE_TO_SCHEMA[kind]
    check(item, load_schema(schema_file), schema_file, "$", errors)
    return errors


# ---------------------------------------------------------------------------
# Deterministic rules (AC-DR-001 section 8 and the hard gates in 3.6)
# ---------------------------------------------------------------------------


def _is_agent(name):
    try:
        import context_keeper
    except ImportError:
        return False
    return context_keeper.is_agent(name)


def finding(code, path, message):
    return {"code": code, "path": path, "message": message}


def walk_labelled(node, path):
    """Yield (path, labelled) for every {value, state} object in an item."""
    if isinstance(node, dict):
        if set(node.keys()) <= {"value", "state", "source"} and "state" in node and "value" in node:
            yield path, node
            return
        for key, val in node.items():
            for found in walk_labelled(val, path + "." + key):
                yield found
    elif isinstance(node, list):
        for i, val in enumerate(node):
            for found in walk_labelled(val, "%s[%d]" % (path, i)):
                yield found


def rule_findings(item, index=None):
    out = []
    kind = item.get("type")
    status = item.get("status")
    ready = status == "READY"

    # Rule 4: evidence labels must match their values (no invented facts).
    for path, lab in walk_labelled(item, "$"):
        if lab["state"] in ("KNOWN", "ASSUMED") and lab["value"] in (None, ""):
            out.append(finding("LABEL_INCONSISTENT", path, "%s value is empty; label it UNKNOWN" % lab["state"]))
        if lab["state"] == "UNKNOWN" and lab["value"] not in (None, ""):
            out.append(finding("LABEL_INCONSISTENT", path, "UNKNOWN must not carry a value; a value here is invented"))

    # WSJF only with usable evidence (rule 7, AC-DR-001 3.2).
    prio = item.get("prioritisation") if kind == "EPIC" else None
    if isinstance(prio, dict) and isinstance(prio.get("inputs"), dict):
        inputs = prio["inputs"]
        states = [v.get("state") for v in inputs.values() if isinstance(v, dict)]
        unknown = states.count("UNKNOWN")
        assumed = states.count("ASSUMED")
        job_size_unknown = (inputs.get("job_size") or {}).get("state") == "UNKNOWN"
        insufficient = unknown >= 2 or job_size_unknown
        method = prio.get("method")
        score = prio.get("score")
        if method == "WSJF" and insufficient:
            out.append(finding("INSUFFICIENT_EVIDENCE_FOR_WSJF", "$.prioritisation",
                               "%d of 4 inputs UNKNOWN%s; return INSUFFICIENT_EVIDENCE_FOR_WSJF, not a score"
                               % (unknown, " (job size UNKNOWN)" if job_size_unknown else "")))
        if method == "WSJF" and score is None and not insufficient:
            out.append(finding("CONTRACT_INVALID", "$.prioritisation.score", "WSJF method needs a score"))
        if method != "WSJF" and score is not None:
            out.append(finding("SCORE_WITHOUT_WSJF", "$.prioritisation.score",
                               "a score is only allowed when the method is WSJF"))
        if method == "WSJF" and not insufficient and assumed * 2 > len(states) and prio.get("confidence") != "LOW":
            out.append(finding("WSJF_CONFIDENCE_OVERSTATED", "$.prioritisation.confidence",
                               "more than half the inputs are ASSUMED; confidence must be LOW"))

    # ADR: agents draft, humans accept.
    if kind == "ADR" and item.get("adr_status") == "ACCEPTED" and not item.get("decided_by"):
        out.append(finding("APPROVAL_REQUIRED", "$.decided_by", "an ACCEPTED ADR needs a named human decider"))

    # Foundation items from /tech foundation (TS-3, TS-4, AC-DR-001 3.3).
    basis = item.get("foundation_basis") if kind in ("SPIKE", "ADR") else None
    if isinstance(basis, dict):
        if not basis.get("gate_criteria"):
            out.append(finding("FOUNDATION_GATE_MISAPPLIED", "$.foundation_basis.gate_criteria",
                               "no gate criterion applies: record the assumption and a reversible slice instead of a %s" % kind.lower()))
        owner = item.get("decision_owner") or {}
        if owner.get("state") == "UNKNOWN":
            out.append(finding("UNOWNED_UNKNOWN", "$.decision_owner", "a foundation item needs a named human decision owner"))
        elif _is_agent(owner.get("value")):
            out.append(finding("APPROVAL_REQUIRED", "$.decision_owner", "an agent cannot own the decision"))
        if kind == "SPIKE" and (item.get("timebox") or {}).get("state") == "UNKNOWN":
            out.append(finding("SPIKE_UNBOUNDED", "$.timebox", "a spike needs a known or assumed timebox"))
        if kind == "ADR":
            if len(item.get("options_considered") or []) < 2:
                out.append(finding("ADR_OPTIONS_MISSING", "$.options_considered",
                                   "a foundation ADR compares at least two options with their trade-offs"))
            if item.get("adr_status") != "PROPOSED":
                out.append(finding("APPROVAL_REQUIRED", "$.adr_status",
                                   "/tech foundation drafts PROPOSED ADRs only; the owner accepts or rejects"))

    if ready and kind not in ("OBJECTIVE",):
        # Rule 1: every Ready item belongs to an Objective and an Epic.
        if kind != "EPIC" and (not item.get("objective_id") or not item.get("epic_id")):
            out.append(finding("NEEDS_CONTEXT", "$", "a Ready item must name its objective_id and epic_id"))
        if kind == "EPIC" and not item.get("objective_id"):
            out.append(finding("NEEDS_CONTEXT", "$", "a Ready epic must name its objective_id"))
        # Gate: problem and available evidence exist.
        problem = item.get("problem") or {}
        if (problem.get("evidence") or {}).get("state") == "UNKNOWN":
            out.append(finding("NEEDS_CONTEXT", "$.problem.evidence",
                               "problem evidence is UNKNOWN; a Ready item needs known or assumed evidence"))
        # Rule 5 and 3.5: UNKNOWN dependencies block Ready when knowledge is required.
        if item.get("depends_on") == "UNKNOWN" and item.get("dependency_knowledge_required", True):
            out.append(finding("DEPENDENCY_UNKNOWN_BLOCKS_READY", "$.depends_on",
                               "depends_on is UNKNOWN and dependency knowledge is required"))
        # Rule 6 and 3.3: material foundational unknowns block Ready.
        for i, fu in enumerate(item.get("foundation_unknowns") or []):
            p = "$.foundation_unknowns[%d]" % i
            if fu.get("resolved"):
                continue
            if fu.get("criteria"):
                out.append(finding("FOUNDATION_BLOCKER_UNRESOLVED", p,
                                   "%s is unresolved and meets: %s" % (fu.get("id"), ", ".join(fu["criteria"]))))
            elif not fu.get("reversible_slice"):
                out.append(finding("FOUNDATION_ASSUMPTION_UNRECORDED", p,
                                   "a non-blocking unknown must name the reversible slice that proceeds on it"))
        # Gate: assumptions are labelled. UNKNOWN assumptions need an owner.
        for i, asm in enumerate(item.get("assumptions") or []):
            if asm.get("state") == "UNKNOWN" and not asm.get("owner"):
                out.append(finding("UNOWNED_UNKNOWN", "$.assumptions[%d]" % i,
                                   "an UNKNOWN on a Ready item needs an owner who will resolve it"))

    # Cross-item checks when a backlog set is given.
    if index is not None:
        for field, expected in (("objective_id", "OBJECTIVE"), ("epic_id", "EPIC"), ("feature_id", "FEATURE")):
            ref = item.get(field)
            if ref and (ref not in index or index[ref].get("type") != expected):
                out.append(finding("ORPHAN_REFERENCE", "$." + field, "%s does not exist in the set" % ref))
        deps = item.get("depends_on")
        if isinstance(deps, list):
            for dep in deps:
                if dep not in index:
                    out.append(finding("ORPHAN_REFERENCE", "$.depends_on", "%s does not exist in the set" % dep))
                elif ready and index[dep].get("status") != "DONE":
                    out.append(finding("BLOCKING_DEPENDENCY_UNRESOLVED", "$.depends_on",
                                       "%s is %s, not DONE" % (dep, index[dep].get("status"))))
    return out


def validate_item(item, index=None, kind=None):
    errors = contract_errors(item, kind)
    findings = [finding("CONTRACT_INVALID", p, m) for p, m in errors]
    if not errors and isinstance(item, dict) and item.get("type") in TYPE_TO_SCHEMA:
        findings += rule_findings(item, index)
    return {
        "id": item.get("id") or item.get("context_id") if isinstance(item, dict) else None,
        "valid": not findings,
        "findings": findings,
    }


def validate_set(items):
    index = {it.get("id"): it for it in items if isinstance(it, dict) and it.get("id")}
    return [validate_item(it, index) for it in items]


def main(argv):
    use_set = "--set" in argv
    paths = [a for a in argv if a != "--set"]
    if not paths:
        print(__doc__)
        return 2
    reports = []
    for path in paths:
        with open(path) as fh:
            data = json.load(fh)
        items = data if isinstance(data, list) else [data]
        results = validate_set(items) if use_set else [validate_item(it) for it in items]
        for r in results:
            r["file"] = path
            reports.append(r)
    print(json.dumps(reports, indent=2))
    return 0 if all(r["valid"] for r in reports) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
