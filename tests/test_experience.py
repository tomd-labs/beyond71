from copy import deepcopy
import json
from pathlib import Path
import unittest

from project71.experience import replay_document, validate_document
from project71.intuition import run_intuition


class ExperienceTests(unittest.TestCase):
    def setUp(self):
        self.doc = run_intuition(steps=12, capture_experience=True)["experience_document"]

    def test_experiences_replay_without_counting_hypotheses(self):
        replay = replay_document(self.doc)
        self.assertEqual(replay["hypotheses_excluded"], 12)
        self.assertEqual(sum(item["observations"] for item in replay["evidence"]["simulated"]), 12)
        self.assertEqual(replay["evidence"]["observed"], [])

    def test_imagined_event_cannot_masquerade_as_feedback(self):
        bad = deepcopy(self.doc)
        bad["events"][0]["observed_feedback"] = bad["events"][1]["observed_feedback"]
        with self.assertRaises(ValueError):
            validate_document(bad)

    def test_linked_validation_must_match_hypothesis_context_and_action(self):
        bad = deepcopy(self.doc)
        bad["events"][1]["situation"]["context"] = "other"
        with self.assertRaises(ValueError):
            validate_document(bad)

    def test_duplicate_events_are_rejected(self):
        bad = deepcopy(self.doc)
        bad["events"].append(bad["events"][0])
        with self.assertRaises(ValueError):
            validate_document(bad)

    def test_observed_and_simulated_records_are_separate(self):
        doc = deepcopy(self.doc)
        event = deepcopy(doc["events"][1])
        event["event_id"] = "observed-test-fixture"
        event["kind"] = "observed"
        event["provenance"] = {"source": "external_observation", "reference": "TEST_FIXTURE_ONLY",
                               "verification": "recorded"}
        doc["events"].append(event)
        replay = replay_document(doc)
        self.assertEqual(sum(item["observations"] for item in replay["evidence"]["simulated"]), 12)
        self.assertEqual(sum(item["observations"] for item in replay["evidence"]["observed"]), 1)

    def test_schema_example_is_valid(self):
        example = Path(__file__).parent.parent / "examples" / "experience-v1.json"
        schema = Path(__file__).parent.parent / "schemas" / "experience-v1.schema.json"
        self.assertEqual(json.loads(schema.read_text())["properties"]["schema_version"]["const"], "1.0.0")
        validate_document(json.loads(example.read_text()))


if __name__ == "__main__":
    unittest.main()
