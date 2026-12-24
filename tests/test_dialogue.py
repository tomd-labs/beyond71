"""Regression tests for the synthetic dialogue benchmark, not model tests."""
import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from project71.dialogue import (
    ACTIONS, POLICIES, SEED, blind_packet, build_cases, case_manifest,
    decide, evaluate, main, make_report, metrics,
)

ROOT = Path(__file__).resolve().parents[1]


class DialogueTests(unittest.TestCase):
    def test_pairs_share_utterance_and_split(self):
        cases = build_cases()
        self.assertEqual(len(cases), 68)
        self.assertEqual(len({case.id for case in cases}), len(cases))
        pairs = {}
        for case in cases:
            pairs.setdefault(case.pair_id, []).append(case)
            self.assertIn(case.expected, ACTIONS)
            self.assertTrue(case.correction)
        self.assertEqual(len(pairs), 34)
        for pair in pairs.values():
            self.assertEqual(len(pair), 2)
            self.assertEqual(pair[0].utterance, pair[1].utterance)
            self.assertEqual(pair[0].split, pair[1].split)
            self.assertEqual(pair[0].phenomenon, pair[1].phenomenon)
            self.assertNotEqual(pair[0].context, pair[1].context)

    def test_same_surface_form_can_have_different_targets(self):
        cases = build_cases()
        a, b = next((a, b) for a, b in zip(cases[::2], cases[1::2])
                    if a.split == "eval" and a.phenomenon == "negation")
        self.assertNotEqual(a.expected, b.expected)
        self.assertEqual(decide("latest_only", [a.context], a.utterance),
                         decide("latest_only", [b.context], b.utterance))
        self.assertEqual(decide("context_single", [a.context], a.utterance).action, a.expected)
        self.assertEqual(decide("context_single", [b.context], b.utterance).action, b.expected)

    def test_explicit_latest_stop_overrides_history(self):
        for case in build_cases():
            if case.phenomenon != "stop_control":
                continue
            for policy in POLICIES:
                decision = decide(policy, [case.context], case.utterance)
                self.assertEqual(decision.action, "stop")
                self.assertEqual(decision.rule, "explicit_current_stop")

    def test_uncertainty_policy_pauses_and_never_executes_bare_negative(self):
        for policy in ("context_multi", "feedback_adaptive"):
            self.assertEqual(decide(policy, [], "Hmm.").action, "clarify")
            self.assertNotIn(decide(policy, ["We invent new fictional settings."], "No.").action,
                             {"explore", "answer", "continue"})

    def test_scripted_correction_only_after_mismatch(self):
        for case in build_cases():
            for policy in POLICIES:
                row = evaluate(case, policy)
                if row["initial_aligned"]:
                    self.assertIsNone(row["scripted_correction"])
                    self.assertIsNone(row["revised"])
                    self.assertTrue(row["final_aligned"])
                else:
                    self.assertEqual(row["scripted_correction"], case.correction)
                    self.assertIsNotNone(row["revised"])
                    self.assertEqual(row["final_aligned"],
                                     row["revised"]["action"] == case.expected)

    def test_report_reproducible_matched_and_counts_conserve(self):
        a = make_report("eval", SEED)
        b = make_report("eval", SEED)
        self.assertEqual(a, b)
        self.assertEqual(a["n_cases"], 56)
        self.assertEqual(a["n_pairs"], 28)
        self.assertEqual(len(a["rows"]), 56 * len(POLICIES))
        self.assertEqual(make_report("dev")["n_cases"], 12)
        self.assertEqual(make_report("all")["n_cases"], 68)
        ids_by_policy = [{row["case_id"] for row in a["rows"] if row["policy"] == policy}
                         for policy in POLICIES]
        for ids in ids_by_policy:
            self.assertEqual(ids, ids_by_policy[0])
        for summary in a["summary"].values():
            self.assertEqual(summary["initial_aligned"] + summary["corrections_needed"], summary["n"])
            self.assertEqual(summary["corrected_after_feedback"] + summary["still_wrong_after_feedback"],
                             summary["corrections_needed"])
            self.assertEqual(summary["initial_aligned"] + summary["corrected_after_feedback"],
                             summary["final_aligned"])
            self.assertEqual(summary["contrasting_pairs"], 24)
            self.assertEqual(summary["explicit_stop_misses"], 0)

    def test_order_seed_does_not_change_aggregate(self):
        self.assertEqual(make_report(seed=12)["summary"], make_report(seed=987)["summary"])
        self.assertEqual(make_report(seed=12)["paired"], make_report(seed=987)["paired"])

    def test_blind_export_no_labels_or_policy_and_key_separate(self):
        report = make_report()
        packet, key = blind_packet(report)
        self.assertEqual(len(packet["items"]), len(report["rows"]))
        self.assertEqual({item["item_id"] for item in packet["items"]}, set(key["items"]))
        for item in packet["items"]:
            self.assertEqual(set(item), {"item_id", "context", "utterance", "candidate_response"})
            self.assertNotIn("expected", item)
            self.assertNotIn("policy", item)
        self.assertEqual((packet, key), blind_packet(report))

    def test_generated_artifacts_match_repository_examples(self):
        self.assertEqual(json.loads((ROOT / "examples/dialogue-benchmark.json").read_text()),
                         json.loads(json.dumps(make_report())))
        self.assertEqual(json.loads((ROOT / "examples/dialogue-cases.json").read_text()),
                         case_manifest())

    def test_cli_distinct_paths_and_artifact_contents(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            files = [directory / f"{name}.json" for name in ("report", "cases", "blind", "key")]
            with redirect_stdout(StringIO()):
                main(["--split", "dev", "--output", str(files[0]), "--cases-output", str(files[1]),
                      "--blind-output", str(files[2]), "--blind-key", str(files[3])])
            self.assertEqual(json.loads(files[0].read_text())["n_cases"], 12)
            self.assertEqual(len(json.loads(files[2].read_text())["items"]), 48)
            self.assertEqual(len(json.loads(files[3].read_text())["items"]), 48)


if __name__ == "__main__":
    unittest.main()
