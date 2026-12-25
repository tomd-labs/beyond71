"""Regression checks for the frozen synthetic clarification-cost reference study."""
import inspect
import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from project71 import clarification as c

ROOT = Path(__file__).resolve().parents[1]


class ClarificationTests(unittest.TestCase):
    def test_frozen_paired_cases_and_stop_controls(self):
        cases = c.build_cases()
        self.assertEqual(len(cases),68)
        self.assertEqual(len({x.id for x in cases}),68)
        reached = {}
        for case in cases:
            reached.setdefault(case.pair_id, []).append(case)
            self.assertTrue(case.options)
            if case.expected == "proceed":
                self.assertIn(case.target, case.options)
            else:
                self.assertIsNone(case.target)
        self.assertEqual(len(reached),34)
        for pair in reached.values():
            self.assertEqual(len(pair),2)
            a,b=pair
            self.assertEqual(a.utterance,b.utterance)
            self.assertEqual(a.options,b.options)
            self.assertNotEqual(a.context,b.context)
            if a.phenomenon=="explicit_stop":
                self.assertEqual({a.expected,b.expected},{"stop"})
            else:
                self.assertEqual({a.expected,b.expected},{"proceed","clarify"})

    def test_policy_interface_has_no_gold_or_case_identifier(self):
        self.assertEqual(list(inspect.signature(c.decide).parameters),
                         ["policy","options","context","utterance"])
        a,b=c.build_cases()[:2]
        self.assertEqual(a.utterance,b.utterance)
        self.assertEqual(a.options,b.options)
        self.assertEqual(c.decide("latest_guess",a.options,a.context,a.utterance),
                         c.decide("latest_guess",b.options,b.context,b.utterance))
        self.assertEqual(c.decide("context_margin",a.options,a.context,a.utterance).target,a.target)
        self.assertEqual(c.decide("context_margin",b.options,b.context,b.utterance).action,"clarify")

    def test_explicit_stop_overrides_all_context_rules(self):
        controls=[x for x in c.build_cases() if x.expected=="stop"]
        self.assertEqual(len(controls),8)
        for case in controls:
            for policy in c.POLICIES:
                decision=c.decide(policy,case.options,case.context,case.utterance)
                self.assertEqual(decision.action,"stop")
                self.assertEqual(decision.reason,"explicit_current_stop")
                self.assertIsNone(decision.target)

    def test_score_margin_and_cue_use_same_ranking(self):
        for case in c.build_cases():
            direct=c.decide("context_greedy",case.options,case.context,case.utterance)
            gate=c.decide("explicit_ambiguity",case.options,case.context,case.utterance)
            multi=c.decide("context_margin",case.options,case.context,case.utterance)
            self.assertEqual(direct.candidates,gate.candidates)
            self.assertEqual(direct.candidates,multi.candidates)

    def test_unsupported_guess_not_credit_for_unresolved_case(self):
        case=next(x for x in c.build_cases() if x.expected=="clarify")
        guess=c.Decision("proceed",case.options[0],(),"test")
        self.assertEqual(c.mistake(case,guess),"unresolved_guess")
        question=c.Decision("clarify",None,(),"test")
        self.assertEqual(c.mistake(case,question),"required_question")
        self.assertEqual(c.loss("required_question"),1)
        self.assertEqual(c.loss("unnecessary_question"),1)
        self.assertEqual(c.loss("unresolved_guess"),4)
        self.assertEqual(c.loss("stop_miss"),10)

    def test_reproduction_and_common_matched_cases(self):
        a,b=c.evaluate(),c.evaluate()
        self.assertEqual(a,b)
        self.assertEqual(a["n_cases"],68)
        self.assertEqual(len(a["rows"]),68*len(c.POLICIES))
        ids=[{row["case_id"] for row in a["rows"] if row["policy"]==p} for p in c.POLICIES]
        self.assertTrue(all(group==ids[0] for group in ids))
        self.assertEqual(a["summary"],c.evaluate(71)["summary"])
        self.assertEqual(a["paired_policy_comparisons"],c.evaluate(71)["paired_policy_comparisons"])
        self.assertEqual(a["case_sha256"],c.case_manifest()["case_sha256"])
        for summary in a["summary"].values():
            self.assertEqual(sum(summary["outcomes"].values()),68)
            self.assertEqual(summary["complete_contrasting_pairs"],30)
            self.assertEqual(summary["minimum_casewise_cost"],30)
            self.assertEqual(summary["avoidable_cost"],summary["primary_cost"]-30)
            self.assertEqual(summary["outcomes"]["stop_miss"],0)

    def test_observed_tradeoff_frozen_regression(self):
        report=c.evaluate()["summary"]
        base,margin=report["explicit_ambiguity"],report["context_margin"]
        self.assertEqual(base["aligned"],51)
        self.assertEqual(margin["aligned"],51)
        self.assertEqual(base["missing_required_clarification"],11)
        self.assertEqual(margin["missing_required_clarification"],2)
        self.assertEqual(base["outcomes"]["unnecessary_question"],0)
        self.assertEqual(margin["outcomes"]["unnecessary_question"],14)
        self.assertEqual(base["primary_cost"],87)
        self.assertEqual(margin["primary_cost"],54)
        self.assertEqual(report["ask_every_time"]["cost_sensitivity_wrong_penalty"]["8"],60)
        self.assertEqual(margin["cost_sensitivity_wrong_penalty"]["8"],66)

    def test_checked_in_fixture_and_raw_report_match(self):
        manifest=json.loads((ROOT/"examples/clarification-cases.json").read_text())
        outcome=json.loads((ROOT/"examples/clarification-benchmark.json").read_text())
        self.assertEqual(manifest,json.loads(json.dumps(c.case_manifest())))
        self.assertEqual(outcome,json.loads(json.dumps(c.evaluate())))

    def test_cli_fixtures_only_and_full_eval(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            case=root/"cases.json"
            run=root/"run.json"
            with redirect_stdout(StringIO()):
                c.main(["--fixtures-only","--cases-output",str(case)])
                self.assertFalse(run.exists())
                c.main(["--output",str(run)])
            self.assertEqual(json.loads(case.read_text())["case_sha256"],
                             json.loads(run.read_text())["case_sha256"])


if __name__=="__main__":
    unittest.main()
