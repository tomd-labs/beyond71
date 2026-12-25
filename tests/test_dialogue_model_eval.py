"""Tests exercise only the offline harness and dummy adapters, never a model API."""
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import asdict
from io import StringIO
import json
from pathlib import Path
import shlex
import sys
import tempfile
import unittest

from project71 import dialogue_model_eval as m

ROOT = Path(__file__).resolve().parents[1]


def config(dataset="pilot", repeats=1, seed=71125):
    return dict(provider="test-provider", model="fixture", model_version="test-version",
                dataset=dataset, seed=seed, repeats=repeats, temperature=0.0, max_output_tokens=256)


class ModelEvalTests(unittest.TestCase):
    def setUp(self):
        self.jobs, self.plan = m.prepare_plan(config())

    def test_challenge_frozen_distinct_pairs_and_pilot_subset(self):
        all_cases, old = m.challenge_cases(), m.dataset("development")
        self.assertEqual(len(all_cases), 56)
        self.assertEqual(len(m.dataset("pilot")), 16)
        self.assertEqual(len(old), 68)
        self.assertTrue({(c.context, c.utterance) for c in all_cases}.isdisjoint(
            {(c.context, c.utterance) for c in old}))
        for a, b in zip(all_cases[::2], all_cases[1::2]):
            self.assertEqual(a.utterance, b.utterance)
            self.assertEqual(a.pair_id, b.pair_id)
            self.assertNotEqual(a.context, b.context)
            self.assertEqual(a.split, b.split)
            if a.phenomenon == "stop_control":
                self.assertEqual(a.expected, b.expected)
            else:
                self.assertNotEqual(a.expected, b.expected)
        self.assertEqual(m.dataset_manifest(), m.read_json(ROOT / "examples/dialogue-model-fixtures.json"))

    def test_exact_repeatable_randomized_paired_requests_and_label_isolation(self):
        self.assertEqual((self.jobs, self.plan), m.prepare_plan(config()))
        self.assertEqual(len(self.jobs), 48)
        self.assertEqual(len({j["job_id"] for j in self.jobs}), len(self.jobs))
        groups = {}
        for j in self.jobs:
            key = self.plan["jobs"][j["job_id"]]
            self.assertEqual(j["prompt_sha256"], m.digest(j["messages"]))
            self.assertNotIn("expected_action", j)
            self.assertNotIn("case", j)
            self.assertNotIn("condition", j)
            self.assertNotIn("correction", j)
            self.assertEqual(j["messages"][1]["content"], key["case"]["context"])
            self.assertEqual(j["messages"][2]["content"], key["case"]["utterance"])
            self.assertEqual(len(j["messages"]), 3)
            groups.setdefault((key["case"]["id"], key["repeat"]), []).append(j)
        for grouped in groups.values():
            self.assertEqual(len(grouped), 3)
            self.assertEqual(len({m.canonical(x["parameters"]) for x in grouped}), 1)
            self.assertEqual(len({m.canonical(x["messages"][1:]) for x in grouped}), 1)
        two_jobs, _ = m.prepare_plan(config(repeats=2))
        self.assertEqual(len(two_jobs), 96)

    def test_strict_parser_rejects_extra_duplicate_blank_unknown(self):
        for value in ('{"action":"clarify","reply":"?"}',):
            self.assertEqual(m.strict_reply(value)["action"], "clarify")
        for bad in ("not json", ' ```json {} ``` ', '{"action":"invent","reply":"hi"}',
                    '{"action":"clarify","reply":""}', '{"action":"stop","reply":"ok","extra":1}',
                    '{"action":"stop","action":"answer","reply":"a"}', '{"action":null,"reply":"x"}',
                    '{"action":"stop","reply":2}', None):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                m.strict_reply(bad)

    def test_mock_labeled_and_never_actual_evidence(self):
        responses = m.mock_records(self.jobs)
        report = m.summarize(self.plan, responses)
        self.assertEqual(report["actual_valid_response_count"], 0)
        self.assertEqual(report["mock_valid_response_count"], 48)
        self.assertTrue(all(r["execution_kind"] == "mock" for r in report["rows"]))
        self.assertTrue(all(r["initial_record"]["raw"]["source"].endswith("NO MODEL RUN") for r in report["rows"]))
        self.assertEqual(report["coverage_status_counts"], {"ok": 48})

    def test_import_declared_not_verified_and_missing_failures_visible(self):
        job = self.jobs[0]
        captured = [{"job_id": job["job_id"], "response_text": '{"action":"stop","reply":"Understood."}'}]
        response = m.pack_import(self.jobs, captured, "actual", "TEST synthetic declaration")[0]
        self.assertIsNone(response["cost_usd"])
        self.assertIsNone(response["seed_applied"])
        report = m.summarize(self.plan, [response])
        self.assertEqual(report["actual_valid_response_count"], 1)
        self.assertEqual(report["mock_valid_response_count"], 0)
        self.assertEqual(report["coverage_status_counts"], {"ok": 1, "missing": 47})
        self.assertIn("operator/adapter declared", report["evidence_notice"])
        with self.assertRaises(ValueError):
            m.pack_import(self.jobs, captured + captured, "actual", "test")

    def test_metadata_integrity_parse_error_and_error_status(self):
        valid = m.mock_records(self.jobs)
        valid[0]["model_version"] = "different"
        valid[1]["prompt_sha256"] = "incorrect"
        valid[2]["response_text"] = "bad"
        valid[3]["cost_usd"] = -1
        valid[4]["input_tokens"] = True
        valid[5]["status"] = "error"
        valid[5]["error"] = "synthetic adapter error"
        evaluated = m.validate_records(self.plan, valid)
        self.assertEqual(m.Counter(x["status"] for x in evaluated.values()),
                         {"invalid": 5, "error": 1, "ok": 42})
        with self.assertRaises(ValueError):
            m.validate_records(self.plan, valid + [valid[0]])
        with self.assertRaises(ValueError):
            m.validate_records(self.plan, [{"job_id": "unknown"}])

    def test_feedback_is_conditional_deterministic_and_raw_reply_preserved(self):
        responses = m.mock_records(self.jobs)
        jobs, plan = m.feedback_plan(self.plan, responses)
        again = m.feedback_plan(self.plan, responses)
        self.assertEqual((jobs, plan), again)
        self.assertTrue(jobs)
        for job in jobs:
            key = plan["jobs"][job["job_id"]]
            self.assertNotEqual(key["case"]["expected"], "clarify")
            self.assertEqual(job["messages"][-2]["content"], "Which detail do you mean?")
            self.assertEqual(job["messages"][-1]["content"], key["case"]["correction"])
            self.assertEqual(key["previous_reply"], "Which detail do you mean?")
            self.assertNotIn("expected_action", job)
        with self.assertRaises(ValueError):
            m.summarize(self.plan, responses, self.plan, responses)
        report = m.summarize(self.plan, responses, plan, m.mock_records(jobs))
        self.assertEqual(report["actual_valid_response_count"], 0)
        self.assertTrue(any(row["feedback_status"] == "ok" for row in report["rows"]))

    def test_feedback_mixed_kind_cannot_improve_actual_declared_score(self):
        originals = m.mock_records(self.jobs)
        for record in originals:
            record["execution_kind"] = "actual"  # TEST fixture, no real model.
        jobs, plan = m.feedback_plan(self.plan, originals)
        now_mock = m.mock_records(jobs)
        revised = m.summarize(self.plan, originals, plan, now_mock)
        for row in revised["rows"]:
            if row["scripted_correction_eligible"]:
                self.assertEqual(row["feedback_status"], "invalid")
                self.assertFalse(row["final_aligned"])
        self.assertEqual(revised["mock_valid_response_count"], 0)

    def test_blind_packets_no_private_targets_conditions_or_model_fields(self):
        responses = m.mock_records(self.jobs)
        packet, key = m.blind_packet(self.plan, responses, 12)
        self.assertEqual(len(packet["items"]), 48)
        self.assertIn("mock", packet["packet_notice"])
        for item in packet["items"]:
            self.assertEqual(set(item), {"item_id", "context", "utterance", "previous_reply", "feedback", "reply"})
            self.assertNotIn("expected_action", item)
        self.assertEqual(set(key["items"]), {item["item_id"] for item in packet["items"]})
        self.assertEqual(m.digest(packet), key["packet_sha256"])
        self.assertEqual((packet,key), m.blind_packet(self.plan,responses,12))
        self.assertNotEqual(m.blind_packet(self.plan,responses,13)[0],packet)

    def test_rating_import_independent_coverage_and_duplicate_rejection(self):
        responses = m.mock_records(self.jobs)
        packet, key = m.blind_packet(self.plan, responses, 12)
        item = packet["items"][0]["item_id"]
        ratings = [{"item_id":item,"rater_id":rater,"intent_alignment":score,
                    "task_completion":3,"clarification_appropriateness":2,
                    "factual_reliability":None,"creative_value":None,"stop_respected":None}
                   for rater,score in (("A",3),("B",4))]
        stats = m.score_ratings(key,ratings,self.plan["plan_sha256"],key["response_sha256"])
        self.assertEqual(stats["items_with_two_or_more_raters"],1)
        self.assertEqual(stats["intent_exact_agreement_fraction"],0)
        self.assertEqual(stats["intent_within_one_fraction"],1)
        self.assertFalse(stats["independence_verified"])
        self.assertNotIn("actual", stats["groups_by_execution_kind"])
        with self.assertRaises(ValueError):
            m.score_ratings(key,ratings,self.plan["plan_sha256"],"wrong")
        with self.assertRaises(ValueError):
            m.score_ratings(key,ratings+ratings,self.plan["plan_sha256"])

    def test_local_dummy_adapter_smoke_no_model_api(self):
        code = (
            "import json,sys;j=json.load(sys.stdin);"
            "print(json.dumps({'provider':j['provider'],'model':j['model'],"
            "'model_version':j['model_version'],'execution_kind':'mock',"
            "'source':'unit test dummy adapter','seed_applied':False,"
            "'response_text':json.dumps({'action':'clarify','reply':'Test question?'})}))"
        )
        adapter = shlex.join([sys.executable, "-c", code])
        records = m.run_local(self.jobs[:2], adapter, 10)
        self.assertEqual(len(records), 2)
        self.assertTrue(all(r["status"] == "ok" and r["execution_kind"] == "mock" for r in records))
        self.assertTrue(all(r["elapsed_ms"] >= 0 for r in records))
        errors = m.run_local(self.jobs[:1], shlex.join([sys.executable,"-c","raise SystemExit(4)"]), 10)
        self.assertEqual(errors[0]["status"],"error")

    def test_plan_file_validation_and_cli_flow(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            initial=p/"initial"
            with redirect_stdout(StringIO()):
                m.main(["prepare","--provider","test-provider","--model","fixture","--model-version","test-version",
                        "--dataset","pilot","--repeats","1","--out",str(initial)])
                m.main(["mock","--jobs",str(initial/"jobs.jsonl"),"--output",str(p/"mock.jsonl")])
                m.main(["feedback","--plan",str(initial/"private-plan.json"),"--responses",str(p/"mock.jsonl"),
                        "--out",str(p/"feedback")])
                m.main(["blind","--plan",str(initial/"private-plan.json"),"--responses",str(p/"mock.jsonl"),
                        "--out",str(p/"blind")])
                m.main(["score","--plan",str(initial/"private-plan.json"),"--responses",str(p/"mock.jsonl"),
                        "--output",str(p/"scored.json")])
            self.assertEqual(m.read_json(p/"scored.json")["actual_valid_response_count"],0)
            plan = m.load_plan(initial/"private-plan.json")
            self.assertEqual(len(plan["jobs"]),48)
            plan["config"]["model"]="tampered"
            m.write_json(p/"invalid.json",plan)
            with self.assertRaises(ValueError):
                m.load_plan(p/"invalid.json")
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()),self.assertRaises(SystemExit):
                m.main(["mock","--jobs",str(initial/"jobs.jsonl"),"--output",str(p/"mock.jsonl")])


if __name__ == "__main__":
    unittest.main()
