import unittest
from project71.core import (ACTIONS, AdaptiveAgent, Feedback, FixedAgent, Observation,
                            Simulation, experiment, run_episode)

class Tests(unittest.TestCase):
    def test_reproducibility(self):
        self.assertEqual(experiment([3, 8], trace=True), experiment([3, 8], trace=True))

    def test_choice_is_available_and_alternatives_transparent(self):
        decision = AdaptiveAgent().decide(Observation(0, "scarcity"))
        self.assertIn(decision.action, ACTIONS)
        self.assertEqual(len(decision.alternatives), len(ACTIONS))
        self.assertTrue(all("uncertainty" in item for item in decision.alternatives))

    def test_feedback_changes_memory_and_exploration(self):
        agent = AdaptiveAgent()
        obs = Observation(0, "scarcity")
        first = agent.decide(obs)
        agent.learn(obs, first, Feedback(.85, .1, .75))
        second = agent.decide(obs)
        chosen = next(item for item in second.alternatives if item["action"] == first.action)
        self.assertEqual(chosen["observations"], 1)
        self.assertEqual(chosen["estimated_utility"], .75)
        self.assertNotEqual(second.action, first.action)
        self.assertEqual(sum(item["observations"] for item in second.alternatives), 1)

    def test_window_forgets_stale_evidence(self):
        agent = AdaptiveAgent(window=2)
        obs = Observation(0, "scarcity")
        for _ in range(4):
            agent.learn(obs, agent.decide(obs), Feedback(.5, .1, .4))
        decision = agent.decide(obs)
        self.assertEqual(sum(a["observations"] for a in decision.alternatives), 2)

    def test_regime_shift_and_replay(self):
        sim = Simulation(71, 71)
        self.assertEqual(sim.regime(0), 0)
        self.assertEqual(sim.regime(70), 1)
        self.assertEqual(sim.feedback(0, ACTIONS[0]), Simulation(71, 71).feedback(0, ACTIONS[0]))
        self.assertEqual(len(run_episode(sim, FixedAgent(), trace=True)["trace"]), 71)

    def test_bad_configuration(self):
        with self.assertRaises(ValueError):
            experiment([])
        with self.assertRaises(ValueError):
            experiment([1], 1)
        with self.assertRaises(ValueError):
            AdaptiveAgent(window=0)

    def test_regret_and_utility_bounds(self):
        result = experiment(range(10))
        for trial in result["episodes"]:
            for name in ("fixed", "adaptive"):
                self.assertGreaterEqual(trial[name]["mean_regret"], 0)
                self.assertTrue(0 <= trial[name]["mean_utility"] <= 1)

if __name__ == "__main__":
    unittest.main()
