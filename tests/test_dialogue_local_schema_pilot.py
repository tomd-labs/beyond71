"""Audit frozen, real local responses without executing model servers/network."""
import hashlib
import copy
import json
from pathlib import Path
import unittest
from project71.dialogue_model_eval import prepare_plan, read_jsonl, summarize

ROOT = Path(__file__).resolve().parents[1] / "examples"
ORIG = ROOT / "dialogue-local-pilot"
SCHEMA = ROOT / "dialogue-local-schema-pilot"
MODELS = ("qwen25-3b", "llama32-3b")


class LocalSchemaPilotTests(unittest.TestCase):
    def test_captured_requests_differ_only_by_schema(self):
        schema = json.loads((SCHEMA / "frozen-schema-protocol.json").read_text())["response_format"]
        for model in MODELS:
            before = {r["job_id"]:r for r in read_jsonl(ORIG/f"{model}-http.jsonl")}
            after = {r["job_id"]:r for r in read_jsonl(SCHEMA/f"{model}-http.jsonl")}
            self.assertEqual(len(before),48)
            self.assertEqual(set(before),set(after))
            for job_id, row in after.items():
                req=dict(row["request"])
                self.assertEqual(req.pop("response_format"),schema)
                self.assertEqual(req,before[job_id]["request"])
                self.assertEqual(row["http_status"],200)
                self.assertIsNone(row["error"])

    def test_raw_http_content_equals_normalized_capture(self):
        for folder in (ORIG,SCHEMA):
            for model in MODELS:
                raw={r["job_id"]:r for r in read_jsonl(folder/f"{model}-http.jsonl")}
                records=read_jsonl(folder/f"{model}-responses.jsonl")
                self.assertEqual(len(records),48)
                self.assertEqual({r["job_id"] for r in records},set(raw))
                for rec in records:
                    response=json.loads(raw[rec["job_id"]]["http_raw_body"])
                    self.assertEqual(response["choices"][0]["message"]["content"],rec["response_text"])
                    self.assertEqual(response["model"],rec["model"])
                    self.assertEqual(response["usage"]["prompt_tokens"],rec["input_tokens"])
                    self.assertEqual(response["usage"]["completion_tokens"],rec["output_tokens"])
                    self.assertEqual(rec["execution_kind"],"actual")

    def test_reproduces_new_and_original_summary_without_model_calls(self):
        for folder in (ORIG,SCHEMA):
            manifest=json.loads((folder/"results-summary.json").read_text())
            for model in MODELS:
                info=manifest["model_runs"][model]
                _,plan=prepare_plan(info["config"])
                self.assertEqual(plan["plan_sha256"],info["plan_sha256"])
                path=folder/f"{model}-responses.jsonl"
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),info["response_sha256"])
                raw=folder/f"{model}-http.jsonl"
                self.assertEqual(hashlib.sha256(raw.read_bytes()).hexdigest(),info["raw_http_sha256"])
                result=summarize(plan,read_jsonl(path))
                self.assertEqual(result["coverage_status_counts"],info["coverage_status_counts"])
                # Python 3.12+ uses a compensated float summation while 3.10
                # uses sequential summation. Only elapsed-millisecond sums
                # may differ by machine rounding; all counts, token totals,
                # labels, hashes and pair outcomes remain exact.
                actual = copy.deepcopy(result["summary_by_execution_kind"]["actual"])
                expected = copy.deepcopy(info["summary"])
                for condition in actual:
                    observed_ms = actual[condition]["metadata"]["elapsed_ms"].pop("total")
                    recorded_ms = expected[condition]["metadata"]["elapsed_ms"].pop("total")
                    self.assertAlmostEqual(observed_ms, recorded_ms, delta=1e-7)
                self.assertEqual(actual, expected)
                self.assertEqual(result["paired_by_execution_kind"]["actual"],info["matched_pairs"])


if __name__=="__main__":
    unittest.main()
