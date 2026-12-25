from dataclasses import replace
import unittest

from project71.reliability import (
    EVALUATION_SEEDS, LEVELS, N_ACTIONS, N_CONTEXTS, POLICIES, SCENARIOS, DEV_SEED,
    benchmark, clues_for, run, world_for,
)


class ReliabilityTests(unittest.TestCase):
    def test_common_cues_monotone_and_extrema_exact(self):
        for seed in range(94000, 94010):
            world = world_for(seed, 71, "drift")
            best = tuple(max(range(N_ACTIONS), key=row.__getitem__) for row in world.initial)
            cues = [clues_for(world, seed, level) for level in LEVELS]
            self.assertTrue(all(a != b for a, b in zip(cues[0], best)))
            self.assertEqual(cues[-1], best)
            for previous, current in zip(cues, cues[1:]):
                for i in range(N_CONTEXTS):
                    if previous[i] == best[i]:
                        self.assertEqual(current[i], best[i])
                    else:
                        self.assertIn(current[i], (previous[i], best[i]))

    def test_world_and_feedback_stream_invariant(self):
        seed = 94001
        stationary = world_for(seed, 71, "stationary")
        drift = world_for(seed, 71, "drift")
        self.assertEqual(stationary.costs, drift.costs)
        self.assertEqual(stationary.initial, drift.initial)
        self.assertEqual(stationary.steps[:35], drift.steps[:35])
        self.assertEqual([s.context for s in stationary.steps], [s.context for s in drift.steps])
        for level in LEVELS:
            _ = clues_for(drift, seed, level)
            self.assertEqual(drift, world_for(seed, 71, "drift"))

    def test_feedback_and_zero_prior_ignore_every_clue_level(self):
        for scenario in SCENARIOS:
            w = world_for(94002, 71, scenario)
            baseline = run(w, clues_for(w, 94002, 0), "feedback")
            for level in LEVELS:
                cue = clues_for(w, 94002, level)
                self.assertEqual(run(w, cue, "feedback"), baseline)
                self.assertEqual(run(w, cue, "zero_prior"), baseline)

    def test_same_budget_and_only_executed_feedback_recorded(self):
        w = world_for(94000, 71, "drift")
        cue = clues_for(w, 94000, .75)
        for policy in POLICIES:
            result = run(w, cue, policy, trace=True)
            self.assertEqual(result["observations"], 71)
            self.assertEqual(len(result["trace"]), 71)
            for t, r in enumerate(result["trace"]):
                self.assertEqual(r["context"], w.steps[t].context)
                self.assertEqual(r["feedback"], w.steps[t].feedback[r["action"]])
                self.assertEqual(r["feedback_provenance"], "simulated")
                self.assertEqual(r["prediction_provenance"], "imagined")

    def test_no_oracle_leakage_first_action(self):
        w = world_for(94003, 71, "stationary")
        cue = clues_for(w, 94003, .75)
        alternate = replace(w, steps=tuple(replace(s, expected=tuple(1-x for x in s.expected),
                                                   feedback=tuple(1-x for x in s.feedback))
                                           for s in w.steps))
        for p in POLICIES:
            a = run(w, cue, p, trace=True)["trace"][0]["action"]
            b = run(alternate, cue, p, trace=True)["trace"][0]["action"]
            self.assertEqual(a, b)

    def test_reproducible_raw_paired_outcomes_and_intervals(self):
        for scenario in SCENARIOS:
            result = benchmark(94000, 3, 12, scenario)
            self.assertEqual(result, benchmark(94000, 3, 12, scenario))
            for level, study in result["reliability"].items():
                self.assertEqual(len(study["episodes"]), 3)
                for policy, summary in study["summary"].items():
                    self.assertEqual(summary["wins"] + summary["losses"] + summary["ties"], 3)
                    self.assertLessEqual(*summary["interval95"])
                self.assertEqual(study["summary"]["zero_prior"]["delta"], 0)
                self.assertEqual(study["summary"]["feedback"], study["summary"]["zero_prior"])

    def test_reserved_batches_are_disjoint(self):
        self.assertLess(DEV_SEED + 3, EVALUATION_SEEDS[0])
        self.assertLess(EVALUATION_SEEDS[0] + 99, EVALUATION_SEEDS[1])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            benchmark(1, 0, 71, "drift")
        with self.assertRaises(ValueError):
            clues_for(world_for(1, 71, "drift"), 1, 1.5)


if __name__ == "__main__":
    unittest.main()
