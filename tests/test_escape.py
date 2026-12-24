from dataclasses import replace
import unittest

from project71.escape import (
    BUDGET, ENERGY, POLICIES, SCENARIOS, Evidence, benchmark, candidates,
    choose, estimate, outcome, run, world_for,
)


class EscapeTests(unittest.TestCase):
    def test_reproducible_paired_benchmark(self):
        for scenario in SCENARIOS:
            result = benchmark(81000, 4, scenario)
            self.assertEqual(result, benchmark(81000, 4, scenario))
            self.assertEqual([e["seed"] for e in result["episodes"]], list(range(81000, 81004)))
            for pair in result["paired"].values():
                counts = [v for k, v in pair.items() if k != "solution_fraction_delta"]
                self.assertEqual(sum(counts), 4)

    def test_constraints_and_immutable_feedback(self):
        for scenario in SCENARIOS:
            world = world_for(81002, scenario)
            for policy in POLICIES:
                result = run(world, policy, trace=True)
                self.assertLessEqual(result["elapsed"], BUDGET)
                self.assertLessEqual(result["energy_used"], ENERGY)
                elapsed, energy, used, phase = 0, ENERGY, set(), 0
                for step in result["trace"]:
                    e = step["executed"]
                    next_phase = int(elapsed >= 35)
                    if phase != next_phase:
                        used.clear()
                    phase = next_phase
                    feasible = candidates(world.tokens, elapsed, energy, used)
                    action = next(a for a in feasible if a.members == e["members"])
                    self.assertEqual(e["feedback"], outcome(world, action, phase))
                    self.assertEqual(e["provenance"], "simulated")
                    self.assertTrue(all(h["provenance"] == "imagined" for h in step["hypotheses"]))
                    elapsed += action.time
                    energy -= action.energy
                    used.add(action.members)
                    self.assertEqual(step["elapsed"], elapsed)
                    self.assertEqual(step["energy"], energy)
                self.assertEqual(result["attempts"], len(result["trace"]))

    def test_lookahead_respects_future_access(self):
        tokens = world_for(81001, "drift").tokens
        before = candidates(tokens, 30, ENERGY, set())
        after = candidates(tokens, 35, ENERGY, set())
        self.assertTrue(any(0 in a.members for a in before))
        self.assertTrue(all(0 not in a.members and 1 not in a.members for a in after))
        self.assertEqual(len(candidates(tokens, 0, ENERGY, set())), 28)

    def test_zero_weight_is_feedback_policy(self):
        for seed in range(81000, 81010):
            world = world_for(seed, "noisy")
            self.assertEqual(run(world, "imagination", 0), run(world, "feedback"))

    def test_hidden_world_cannot_influence_first_action(self):
        world = world_for(81000, "drift")
        changed = replace(world, early=tuple(-x for x in world.early),
                          late=tuple(-x for x in world.late))
        for policy in POLICIES:
            a = run(world, policy, trace=True)["trace"][0]["executed"]["members"]
            b = run(changed, policy, trace=True)["trace"][0]["executed"]["members"]
            self.assertEqual(a, b)

    def test_feedback_changes_prediction_not_hypotheses(self):
        world = world_for(81003, "stationary")
        action = next(a for a in candidates(world.tokens, 0, ENERGY, set()) if a.members == (0,))
        before = estimate(action, world.tokens, [], 0, 1)
        after = estimate(action, world.tokens, [Evidence((0,), 0, -9)], 0, 1)
        self.assertLess(after[0], before[0])
        self.assertLess(after[1], before[1])
        self.assertEqual(estimate(action, world.tokens, [Evidence((0,), 0, -9)], 1, 1), before)

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            benchmark(1, 0, "drift")
        with self.assertRaises(ValueError):
            benchmark(1, 1, "drift", float("nan"))


if __name__ == "__main__":
    unittest.main()
