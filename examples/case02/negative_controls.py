"""Deliberately stress the original ProofKit verifier, without strengthening it after observing failures."""
import json
from pathlib import Path
from proofkit import verify

cases = [
    ("valid_exact_number", "The adaptive prior completed 77% of transition worlds.", ["E1"], True),
    ("unsupported_number", "The system achieved 100%.", ["E1"], False),
    ("unknown_citation", "The system achieved 77%.", ["E99"], False),
    ("missing_citation", "The system achieved 77%.", [], False),
    ("wrong_condition", "Misleading cues improved completion to 77%.", ["E1"], False),
    ("reversed_direction", "In transition worlds, adaptive performance fell from 77% to 49%.", ["E1"], False),
    ("unsupported_causality", "The method eliminates hallucinations in all deployed AI agents.", ["E3"], False),
    ("number_without_percent", "All 999 participants completed the task.", ["E1"], False),
]
rows=[]
for name, body, cite, expected in cases:
    accepted=verify({"body":body, "cite":cite})
    rows.append({"case":name,"body":body,"cite":cite,"expected_accept":expected,"observed_accept":accepted,"agreement":accepted==expected})
report={"scope":"hand-authored diagnostic controls, not a statistical benchmark","cases":rows,"agreement":sum(x["agreement"] for x in rows),"total":len(rows),"false_accepts":sum(x["observed_accept"] and not x["expected_accept"] for x in rows),"negative_cases":sum(not x["expected_accept"] for x in rows)}
Path("negative-controls.json").write_text(json.dumps(report,indent=2)+"\n")
print(report)
