from dataclasses import replace
import unittest

from project71.transfer import (
    Action, DEV_ROLES, ENERGY, FAMILIES, GOAL, POLICIES, TIME,
    benchmark, execute, feasible, run, world_for,
)


class TransferTests(unittest.TestCase):
    def test_full_reproducibility_and_paired_counts(self):
        for family in FAMILIES:
            a = benchmark(91000, 2, family)
            self.assertEqual(a, benchmark(91000, 2, family))
            for stats in a["paired_vs_feedback"].values():
                self.assertEqual(stats["win"] + stats["loss"] + stats["tie"], 2)

    def test_matched_budgets_feedback_and_provenance(self):
        for family in FAMILIES:
            w = world_for(91002, family)
            for p in POLICIES:
                r = run(w, p, trace=True)
                elapsed, energy, used, charge = 0, ENERGY, set(), 0
                for step in r["trace"]:
                    a = next(a for a in feasible(w.objects, elapsed, energy, used)
                             if step["kind"] == a.kind and step["items"] == a.items)
                    self.assertEqual(execute(w, a, elapsed), step["feedback"])
                    self.assertEqual(step["prediction_provenance"], "imagined")
                    self.assertEqual(step["feedback_provenance"], "simulated")
                    if a.kind == "use":
                        charge = max(0, charge + step["feedback"])
                    self.assertEqual(charge, step["charge"])
                    elapsed += a.time
                    energy -= a.energy
                    used.add((a.kind, a.items))
                    self.assertEqual(step["time"], elapsed)
                    self.assertEqual(step["energy"], energy)
                self.assertLessEqual(elapsed, TIME)
                self.assertGreaterEqual(energy, 0)
                self.assertEqual(r["solved"], charge >= GOAL)
                self.assertEqual(r["attempts"] + r["probes"], len(r["trace"]))
                if p in ("planning", "no_probe"):
                    self.assertEqual(r["probes"], 0)

    def test_hidden_effects_cannot_change_first_decision(self):
        w = world_for(91000, "both")
        other = replace(w, effects=tuple(-x for x in w.effects), rule="sum")
        for p in POLICIES:
            a, b = (run(x, p, trace=True)["trace"][0] for x in (w, other))
            self.assertEqual((a["kind"], a["items"]), (b["kind"], b["items"]))

    def test_roles_actually_change_transitions(self):
        w = world_for(91000, "familiar")
        objects = tuple(replace(o, role="D" if i % 2 == 0 else "E") for i, o in enumerate(w.objects))
        other = replace(w, objects=objects)
        a = Action("use", (0, 1), 9, 2)
        self.assertNotEqual(execute(w, a, 0), execute(other, a, 0))
        self.assertIn(("A", "B"), DEV_ROLES)
        self.assertNotIn(("D", "E"), DEV_ROLES)
        for p in POLICIES:
            self.assertEqual(run(w, p)["novel_pairs"], 0)
            r = run(other, p)
            self.assertLessEqual(r["positive_novel_pairs"], r["novel_pairs"])

    def test_probe_returns_observation_and_has_cost(self):
        w = world_for(91001, "hidden_change")
        a = next(a for a in feasible(w.objects, 0, ENERGY, set()) if a.kind == "probe")
        self.assertEqual(execute(w, a, 0), w.effects[a.items[0]])
        self.assertEqual(execute(w, a, 27), w.late[a.items[0]])
        self.assertGreater(a.time, 0)
        self.assertGreater(a.energy, 0)
        self.assertTrue(all(0 not in a.items for a in feasible(w.objects, 30, ENERGY, set())))

    def test_zero_trial_invalid(self):
        with self.assertRaises(ValueError):
            benchmark(1, 0, "familiar")


if __name__ == "__main__":
    unittest.main()
