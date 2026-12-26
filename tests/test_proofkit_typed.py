"""Regression checks for typed evidence gate; authored with implementation."""
import copy
import importlib.util
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "examples" / "case02"
spec = importlib.util.spec_from_file_location("proofkit_typed", HERE / "proofkit_typed.py")
typed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(typed)

class TestTypedEvidence(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((HERE / "typed-evidence.json").read_text())
        self.indexed = typed.validate_registry(self.registry)
        self.fixture = json.loads((HERE / "typed-heldout-fixture.json").read_text())

    def test_frozen_diagnostic(self):
        for c in self.fixture["cases"]:
            with self.subTest(id=c["id"]):
                self.assertEqual(c["expected"], typed.verify_typed(c, self.indexed)["status"])

    def test_mutated_source_span_fails(self):
        self.registry["records"][0]["source_span"] = self.registry["records"][0]["source_span"].replace("49%", "48%")
        with self.assertRaises(ValueError):
            typed.validate_registry(self.registry)

    def test_mutated_scope_fails(self):
        self.registry["records"][0]["claim"]["scope"] = "production_models"
        with self.assertRaises(ValueError):
            typed.validate_registry(self.registry)

    def test_duplicate_registry_id_fails(self):
        self.registry["records"].append(copy.deepcopy(self.registry["records"][0]))
        with self.assertRaises(ValueError):
            typed.validate_registry(self.registry)

    def test_extra_prose_abstains(self):
        c = copy.deepcopy(self.fixture["cases"][0])
        c["body"] += " More importantly, this guarantees earnings."
        self.assertEqual(typed.UNKNOWN, typed.verify_typed(c, self.indexed)["status"])

    def test_malformed_unhashable_kind_fails(self):
        c = copy.deepcopy(self.fixture["cases"][0])
        c["claim"]["kind"] = []
        self.assertEqual(typed.REJECTED, typed.verify_typed(c, self.indexed)["status"])

    def test_unhashable_citation_fails(self):
        c = copy.deepcopy(self.fixture["cases"][0])
        c["cite"] = [["E1"]]
        self.assertEqual(typed.REJECTED, typed.verify_typed(c, self.indexed)["status"])

if __name__ == "__main__":
    unittest.main()
