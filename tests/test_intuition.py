from random import Random
import unittest

from project71.core import Observation
from project71.intuition import (ContextualExperienceAgent, OPTIONS, STATES,
                                 feedback_for, run_intuition)


class IntuitionTests(unittest.TestCase):
    def test_unobserved_benefit_and_hazard_are_unknown(self):
        agent = ContextualExperienceAgent()
        decision = agent.decide(Observation(0, STATES[0], OPTIONS))
        for alternative in decision.alternatives:
            self.assertIsNone(alternative["estimated_benefit"])
            self.assertIsNone(alternative["estimated_hazard"])
            self.assertEqual(alternative["observations"], 0)

    def test_components_update_only_for_selected_action(self):
        agent = ContextualExperienceAgent()
        obs = Observation(0, STATES[0], OPTIONS)
        chosen = agent.decide(obs)
        feedback = feedback_for(obs.context, chosen.action, Random(71))
        agent.learn(obs, chosen, feedback)
        after = agent.decide(obs)
        record = next(a for a in after.alternatives if a["action"] == chosen.action)
        self.assertEqual(record["estimated_benefit"], feedback.outcome)
        self.assertEqual(record["estimated_hazard"], feedback.cost)
        self.assertEqual(record["estimated_utility"], feedback.utility)
        self.assertEqual(sum(a["observations"] for a in after.alternatives), 1)
        other = agent.decide(Observation(0, STATES[1], OPTIONS))
        self.assertTrue(all(a["observations"] == 0 for a in other.alternatives))

    def test_learned_choices_depend_on_context(self):
        # Multiple independent seeds verify the behavior rather than one
        # cherry-picked trajectory. No fixture dictates the learned choice.
        for seed in (1, 11, 71, 123, 999):
            with self.subTest(seed=seed):
                result = run_intuition(seed=seed)
                self.assertTrue(result["context_dependent_choice"])
                self.assertEqual(result["probes"][STATES[0]]["selected_action"], OPTIONS[1])
                self.assertEqual(result["probes"][STATES[1]]["selected_action"], OPTIONS[2])
                # The same moderate-exposure option has a different learned
                # value depending on state, not a globally good/bad label.
                values = [next(a for a in result["probes"][state]["alternatives"]
                               if a["action"] == OPTIONS[1]) for state in STATES]
                self.assertGreater(values[0]["estimated_utility"], values[1]["estimated_utility"])
                self.assertGreater(values[0]["estimated_benefit"], values[1]["estimated_benefit"])

    def test_reproducibility_and_bounds(self):
        result = run_intuition()
        self.assertEqual(result, run_intuition())
        for probe in result["probes"].values():
            for a in probe["alternatives"]:
                self.assertTrue(0 <= a["estimated_utility"] <= 1)
                self.assertGreaterEqual(a["uncertainty"], 0)


if __name__ == "__main__":
    unittest.main()
