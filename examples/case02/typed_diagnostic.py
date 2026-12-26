"""Matched comparison for the frozen CASE02 held-out diagnostic."""
import argparse
import ast
import hashlib
import json
import re
from pathlib import Path

def legacy_verifier(original_source, source_snapshot):
    """Evaluate the original verifier definition and constants without writing its existing report."""
    module = ast.parse(original_source)
    nodes = []
    for node in module.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "claims" for t in node.targets):
            nodes.append(node)
        if isinstance(node, ast.FunctionDef) and node.name == "verify":
            nodes.append(node)
    if len(nodes) != 2:
        raise ValueError("legacy verifier definition not found")
    ns = {"re": re, "src": "https://tomdlabs.com/" + source_snapshot["slug"] + "/"}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "<legacy proofkit.py>", "exec"), ns)
    ns["byid"] = {c["id"]: c for c in ns["claims"]}
    return ns["verify"]

def compare(fixture_text, original_source, snapshot, evidence_text, verify_typed, validate_registry):
    fixture = json.loads(fixture_text)
    indexed = validate_registry(json.loads(evidence_text))
    old_verify = legacy_verifier(original_source, snapshot)
    rows = []
    for c in fixture["cases"]:
        verdict = verify_typed(c, indexed)
        old = old_verify({"body": c["body"], "cite": c["cite"]})
        rows.append({
            "id": c["id"], "body": c["body"], "cite": c["cite"], "claim": c["claim"],
            "expected": c["expected"], "reason": c["reason"],
            "legacy_accept": old, "typed_result": verdict,
            "legacy_gate_agrees": old == (c["expected"] == "SUPPORTED"),
            "typed_gate_agrees": (verdict["status"] == "SUPPORTED") == (c["expected"] == "SUPPORTED"),
            "typed_exact_agrees": verdict["status"] == c["expected"],
        })
    positives = [r for r in rows if r["expected"] == "SUPPORTED"]
    denied = [r for r in rows if r["expected"] != "SUPPORTED"]
    report = {
        "scope": fixture["authorship"],
        "fixture_sha256": hashlib.sha256(fixture_text.encode()).hexdigest(),
        "legacy_source_sha256": hashlib.sha256(original_source.encode()).hexdigest(),
        "evidence_sha256": hashlib.sha256(evidence_text.encode()).hexdigest(),
        "cases": rows,
        "summary": {
            "cases": len(rows), "expected_supported": len(positives), "expected_not_publishable": len(denied),
            "expected_rejected": sum(r["expected"] == "REJECTED" for r in rows),
            "expected_unknown": sum(r["expected"] == "UNKNOWN" for r in rows),
            "legacy_gate_agreement": sum(r["legacy_gate_agrees"] for r in rows),
            "legacy_false_accepts": sum(r["legacy_accept"] for r in denied),
            "legacy_supported_accepts": sum(r["legacy_accept"] for r in positives),
            "typed_gate_agreement": sum(r["typed_gate_agrees"] for r in rows),
            "typed_exact_status_agreement": sum(r["typed_exact_agrees"] for r in rows),
            "typed_false_accepts": sum(r["typed_result"]["status"] == "SUPPORTED" for r in denied),
            "typed_supported_accepts": sum(r["typed_result"]["status"] == "SUPPORTED" for r in positives),
            "typed_abstentions": sum(r["typed_result"]["status"] == "UNKNOWN" for r in rows),
            "legacy_accepts_among_expected_rejected": sum(r["legacy_accept"] for r in rows if r["expected"] == "REJECTED"),
            "legacy_accepts_among_expected_unknown": sum(r["legacy_accept"] for r in rows if r["expected"] == "UNKNOWN"),
        },
    }
    return report

def main():
    from proofkit_typed import verify_typed, validate_registry
    folder = Path(__file__).resolve().parent
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, help="Optional new JSON report path; defaults to stdout")
    opts = p.parse_args()
    read = lambda name: (folder / name).read_text(encoding="utf-8")
    report = compare(read("typed-heldout-fixture.json"), read("proofkit.py"),
                     json.loads(read("source-snapshot.json")), read("typed-evidence.json"),
                     verify_typed, validate_registry)
    text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if opts.output:
        opts.output.write_text(text, encoding="utf-8")
    print(json.dumps(report["summary"], indent=2))

if __name__ == "__main__":
    main()
