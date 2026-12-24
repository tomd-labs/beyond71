import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from project71.cafe import (EXPANDED, NARROW, POLICIES, SCENARIOS, CafeDay,
                           ImaginationPolicy, demand_schedule, experiment,
                           feedback_for, run_policy)
from project71.core import Observation
from project71.experience import replay_document


class CafeTests(unittest.TestCase):
    def test_identical_reproducible_demands(self):
        first = demand_schedule(7100, days=30)
        self.assertEqual(first, demand_schedule(7100, days=30))
        self.assertNotEqual(first, demand_schedule(7101, days=30))
        self.assertEqual(len(first), 30)

    def test_same_order_can_help_or_harm_by_context(self):
        low, high = 6, 26
        self.assertGreater(feedback_for("order_06", low).utility,
                           feedback_for("order_26", low).utility)
        self.assertGreater(feedback_for("order_26", high).utility,
                           feedback_for("order_06", high).utility)
        excess = feedback_for("order_26", 6)
        self.assertEqual((excess.served, excess.waste, excess.unmet), (6, 20, 0))

    def test_fair_action_budget_and_demand_per_pair(self):
        for scenario in SCENARIOS:
            result = experiment([12, 13], days=22, scenario=scenario)
            config = result["configuration"]
            self.assertEqual(config["actions_per_day"], 1)
            self.assertEqual(config["menus"][POLICIES[0]], NARROW)
            self.assertEqual(config["menus"][POLICIES[1]], config["menus"][POLICIES[2]])
            for row in result["episodes"]:
                self.assertEqual({row[name]["executed_actions"] for name in POLICIES}, {22})
                self.assertEqual(len({row[name]["total_demand"] for name in POLICIES}), 1)
                for name in POLICIES:
                    self.assertGreaterEqual(row[name]["mean_regret"], 0)
                    self.assertTrue(0 <= row[name]["mean_utility"] <= 1)
            for pair in result["comparisons"]:
                self.assertEqual(pair["wins"] + pair["ties"] + pair["losses"], 2)

    def test_every_policy_receives_same_daily_context_and_actual_demand(self):
        schedule = demand_schedule(7100, days=12, scenario="drift")
        result = experiment([7100], days=12, scenario="drift", capture_experience=True)
        row = result["episodes"][0]
        expected = [(entry.context, entry.demand) for entry in schedule]
        for name in POLICIES:
            records = row[name]["experience_document"]["events"]
            executed = [event for event in records if event["kind"] == "simulated"]
            self.assertEqual([(event["situation"]["context"],
                               event["observed_operating_metrics"]["demand"])
                              for event in executed], expected)
            self.assertEqual(len(executed), 12)
            self.assertEqual(sum(item["observations"] for item in
                row[name]["experience_replay"]["evidence"]["simulated"]), 12)

    def test_zero_forecast_weight_matches_expanded_policy(self):
        schedule = demand_schedule(7100)
        plain = run_policy(schedule, "adaptive_expanded")
        disabled = run_policy(schedule, "imagination_expanded", weight=0)
        self.assertEqual(plain, disabled)

    def test_imagined_ranking_does_not_create_observations(self):
        agent = ImaginationPolicy()
        obs = Observation(0, "busy", EXPANDED)
        first = agent.decide(obs)
        self.assertTrue(all(a["predicted_utility"] is None for a in first.alternatives))
        self.assertEqual(agent.context_count["busy"], 0)
        agent.learn(obs, first, feedback_for(first.action, 26))
        after = agent.decide(Observation(1, "busy", EXPANDED))
        guess = next(a for a in after.alternatives if a["action"] == "order_26")
        self.assertEqual(after.action, "order_26")  # forecast prioritizes an untested choice
        self.assertEqual(guess["observations"], 0)  # prediction has not been observed
        self.assertIsNotNone(guess["predicted_utility"])
        self.assertEqual(guess["demand_observations"], 1)
        self.assertEqual(len(agent.demand_memory["busy"]), 1)
        self.assertEqual(agent.context_count["busy"], 1)
        quiet = agent.decide(Observation(2, "quiet", EXPANDED))
        self.assertTrue(all(a["predicted_utility"] is None for a in quiet.alternatives))

    def test_experience_replay_excludes_imagined_outcomes(self):
        schedule = tuple(CafeDay("quiet", d) for d in (4, 5, 8, 2, 6, 11))
        result = run_policy(schedule, "imagination_expanded", capture_experience=True)
        document = result["experience_document"]
        self.assertEqual(len(document["events"]), len(schedule) * 2)
        for i in range(0, len(document["events"]), 2):
            idea, executed = document["events"][i:i+2]
            self.assertEqual(idea["kind"], "imagined")
            self.assertIsNone(idea["observed_feedback"])
            self.assertNotIn("observed_operating_metrics", idea)
            self.assertEqual(executed["parent_hypothesis_id"], idea["event_id"])
            self.assertEqual(executed["observed_operating_metrics"]["demand"], schedule[i//2].demand)
        replay = replay_document(document)
        self.assertEqual(replay["hypotheses_excluded"], len(schedule))
        self.assertEqual(sum(row["observations"] for row in replay["evidence"]["simulated"]), len(schedule))
        self.assertEqual(replay["evidence"]["observed"], [])

    def test_cli_exports_and_replays(self):
        with tempfile.TemporaryDirectory() as folder:
            log, report = Path(folder) / "experience.json", Path(folder) / "report.json"
            output = subprocess.run([sys.executable, "-m", "project71.cafe", "--seed", "7000",
                "--trials", "1", "--days", "12", "--scenario", "stationary", "--output", str(report),
                "--experience-log", str(log)], capture_output=True, text=True, check=True)
            self.assertIn("imagination_expanded", output.stdout)
            result = json.loads(report.read_text())
            self.assertEqual(result["stationary"]["configuration"]["days"], 12)
            self.assertEqual(replay_document(json.loads(log.read_text()))["hypotheses_excluded"], 12)


if __name__ == "__main__":
    unittest.main()
