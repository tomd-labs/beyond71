"""Conservative typed evidence contract for CASE 02; not general semantic entailment."""
from __future__ import annotations
import json
import re
from pathlib import Path

SUPPORTED = "SUPPORTED"
REJECTED = "REJECTED"
UNKNOWN = "UNKNOWN"

COMPARISON_TYPES = {
    "kind": str, "scope": str, "condition": str, "policy": str,
    "comparator": str, "metric": str, "unit": str,
    "policy_value": int, "comparator_value": int, "delta": int,
    "delta_unit": str, "direction": str, "paired_worlds": int,
    "seed_first": int, "seed_last": int,
}
QUESTION_TYPES = {"kind": str, "scope": str, "question": str}
PIN = "813d57aa6024378338bf3f1de083a0379f0485ca"
PRIMARY = f"https://github.com/tomd-labs/beyond71/blob/{PIN}/docs/transfer-experiment.md"

def check_shape(c):
    if type(c) is not dict:
        return "claim must be a typed object"
    schema = {"comparison": COMPARISON_TYPES, "research_question": QUESTION_TYPES}.get(c.get("kind")) if type(c.get("kind")) is str else None
    if schema is None:
        return "unknown claim kind"
    if set(c) != set(schema):
        return "missing or unexpected typed fields"
    for field, typ in schema.items():
        if type(c[field]) is not typ:
            return f"wrong type for {field}"
    if c["kind"] == "comparison":
        if not (0 <= c["policy_value"] <= 100 and 0 <= c["comparator_value"] <= 100):
            return "completion percentage outside bounds"
        delta = c["policy_value"] - c["comparator_value"]
        direction = "higher" if delta > 0 else "lower" if delta < 0 else "equal"
        if c["delta"] != delta or c["direction"] != direction:
            return "delta or direction contradicts endpoints"
        if c["paired_worlds"] <= 0 or c["seed_last"] - c["seed_first"] + 1 != c["paired_worlds"]:
            return "paired-world count and seed range disagree"
        if c["unit"] != "percent" or c["delta_unit"] != "percentage_points":
            return "incompatible measurement units"
    return None

def canonical_prose(c):
    """Only this controlled output is verified; all unconstrained prose abstains."""
    if c["kind"] == "research_question":
        return "Research question: " + c["question"]
    policy = {"adaptive_prior": "adaptive prior"}[c["policy"]]
    comparator = {"feedback_only": "feedback-only"}[c["comparator"]]
    return (
        f'In {c["paired_worlds"]} paired synthetic {c["condition"]} worlds '
        f'(seeds {c["seed_first"]}–{c["seed_last"]}), {policy} completion was '
        f'{c["policy_value"]}%, versus {c["comparator_value"]}% for {comparator} '
        f'({c["delta"]:+d} percentage points; {c["direction"]}).'
    )

def validate_registry(registry):
    """Check internal consistency with archived verbatim source span; not source authenticity."""
    if registry.get("schema_version") != 1:
        raise ValueError("unknown evidence schema")
    indexed = {}
    for rec in registry["records"]:
        id_ = rec["id"]
        if id_ in indexed:
            raise ValueError("duplicate evidence ID")
        c = rec["claim"]
        problem = check_shape(c)
        if problem:
            raise ValueError(f"invalid evidence record {id_}: {problem}")
        if c["kind"] == "comparison":
            if rec["source"] != PRIMARY:
                raise ValueError("unrecognized comparison source revision")
            cells = [p.strip() for p in rec["source_span"].strip("|").split("|")]
            values = (cells[0].lower(), int(cells[2].rstrip("%")), int(cells[4].rstrip("%")), int(re.match(r"[+−-]?\d+", cells[-1])[0].replace("−", "-")))
            if values != (c["condition"], c["comparator_value"], c["policy_value"], c["delta"]):
                raise ValueError("archived source row and typed endpoints disagree")
            context = f'{c["paired_worlds"]} paired worlds per condition, seeds {c["seed_first"]}–{c["seed_last"]}. Completion fractions are for the synthetic objective only.'
            if context not in rec["context_span"] or any(c[k] != v for k,v in {
                "scope":"synthetic_objective","policy":"adaptive_prior",
                "comparator":"feedback_only","metric":"completion"
            }.items()):
                raise ValueError("comparison context does not match source contract")
        elif rec["source_span"] != c["question"] or c["scope"] != "open_question" or c["question"][-1:] != "?":
            raise ValueError("question evidence must remain an open question")
        indexed[id_] = rec
    return indexed

def verify_typed(case, indexed):
    """SUPPORTED only if all typed fields and controlled prose match a cited record."""
    body, cite, claim = case.get("body"), case.get("cite"), case.get("claim")
    if type(body) is not str or type(cite) is not list or not cite:
        return {"status": REJECTED, "reason": "malformed text or missing citations"}
    if any(type(v) is not str or v not in indexed for v in cite):
        return {"status": REJECTED, "reason": "unknown or malformed citation"}
    if claim is None:
        return {"status": UNKNOWN, "reason": "free prose has no typed claim; manual review required"}
    problem = check_shape(claim)
    if problem:
        return {"status": REJECTED, "reason": problem}
    matched = [id_ for id_ in cite if claim == indexed[id_]["claim"]]
    if not matched:
        # A shape-valid object is still insufficient without exact cited evidence.
        return {"status": REJECTED, "reason": "typed relationship/context/scope does not match cited evidence"}
    canonical = canonical_prose(claim)
    if body.strip() != canonical:
        return {"status": UNKNOWN, "reason": "unverified prose differs from controlled rendering; manual review required", "canonical": canonical}
    return {"status": SUPPORTED, "reason": "typed claim and controlled text match cited evidence", "matched": matched}

def load_evidence(path=None):
    path = Path(path) if path else Path(__file__).with_name("typed-evidence.json")
    return validate_registry(json.loads(path.read_text(encoding="utf-8")))
