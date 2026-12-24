"""Versioned experience substrate: hypotheses are not observations."""
from __future__ import annotations

from argparse import ArgumentParser
from collections import defaultdict
import json
from pathlib import Path
from math import isfinite
from statistics import mean

SCHEMA_VERSION = "1.0.0"
SOURCES = {"imagined": "agent_hypothesis", "simulated": "executed_simulation", "observed": "external_observation"}


def _number(value, *, unit=False, nullable=False):
    if value is None and nullable:
        return
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        raise ValueError("expected a finite number")
    if value < 0 or (unit and value > 1):
        raise ValueError("number outside permitted range")


def make_event(event_id: str, kind: str, context: str, alternatives: list[dict], action: str,
               feedback=None, parent_hypothesis_id: str | None = None,
               provenance_reference: str = "") -> dict:
    """Translate a decision/feedback pair into a schema-compatible record."""
    return {
        "event_id": event_id,
        "kind": kind,
        "situation": {"context": context, "attributes": {}},
        "alternatives": [
            {"action": item["action"], "expected_outcome": {
                "benefit": item.get("estimated_benefit"),
                "hazard": item.get("estimated_hazard"),
                "utility": item.get("estimated_utility"),
            }, "uncertainty": item.get("uncertainty"), "observations": item.get("observations", 0)}
            for item in alternatives
        ],
        "action": action,
        "observed_feedback": None if feedback is None else {
            "benefit": feedback.outcome, "hazard": feedback.cost, "utility": feedback.utility},
        "provenance": {"source": SOURCES[kind], "reference": provenance_reference,
                       "verification": "hypothesis" if kind == "imagined" else "recorded"},
        "parent_hypothesis_id": parent_hypothesis_id,
    }


def validate_document(document: dict) -> None:
    """Dependency-free semantic validation supplementing the JSON Schema.

    This validates record structure and provenance separation, not external
    factual accuracy or the legitimacy of a claim made by a data source.
    """
    if not isinstance(document, dict) or document.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported experience schema version")
    if not isinstance(document.get("events"), list):
        raise ValueError("events must be an array")
    seen = {}
    for event in document["events"]:
        if not isinstance(event, dict):
            raise ValueError("event must be an object")
        required = {"event_id", "kind", "situation", "alternatives", "action",
                    "observed_feedback", "provenance", "parent_hypothesis_id"}
        if not required.issubset(event):
            raise ValueError("event missing required fields")
        ident, kind = event["event_id"], event["kind"]
        if not isinstance(ident, str) or not ident or ident in seen:
            raise ValueError("event IDs must be unique nonempty strings")
        if not isinstance(kind, str) or kind not in SOURCES:
            raise ValueError("unknown experience kind")
        situation = event["situation"]
        if not isinstance(situation, dict) or not isinstance(situation.get("context"), str) or not situation["context"] or not isinstance(situation.get("attributes"), dict):
            raise ValueError("situation must contain a context and attributes")
        options = set()
        if not isinstance(event["alternatives"], list) or not event["alternatives"]:
            raise ValueError("alternatives must be a nonempty array")
        for option in event["alternatives"]:
            if not isinstance(option, dict):
                raise ValueError("alternative must be an object")
            action = option.get("action")
            if not isinstance(action, str) or not action or action in options:
                raise ValueError("alternative actions must be unique nonempty strings")
            options.add(action)
            expected = option.get("expected_outcome")
            if not isinstance(expected, dict) or not {"benefit", "hazard", "utility"}.issubset(expected):
                raise ValueError("expected_outcome must contain benefit/hazard/utility")
            for key in ("benefit", "hazard", "utility"):
                _number(expected[key], unit=True, nullable=True)
            if "uncertainty" not in option:
                raise ValueError("alternative must include uncertainty")
            _number(option["uncertainty"], nullable=True)
            observations = option.get("observations")
            if isinstance(observations, bool) or not isinstance(observations, int) or observations < 0:
                raise ValueError("observations must be a nonnegative integer")
        if not isinstance(event["action"], str) or event["action"] not in options:
            raise ValueError("selected/proposed action is not a recorded alternative")
        provenance = event["provenance"]
        if not isinstance(provenance, dict) or provenance.get("source") != SOURCES[kind]:
            raise ValueError("kind and provenance source do not match")
        if not isinstance(provenance.get("reference"), str) or not provenance["reference"]:
            raise ValueError("provenance reference required")
        feedback = event["observed_feedback"]
        if kind == "imagined":
            if feedback is not None or provenance.get("verification") != "hypothesis":
                raise ValueError("imagined hypotheses cannot carry observed feedback")
        else:
            if not isinstance(feedback, dict) or provenance.get("verification") != "recorded":
                raise ValueError("recorded experience requires feedback")
            for key in ("benefit", "hazard", "utility"):
                if key not in feedback:
                    raise ValueError("feedback component missing")
                _number(feedback[key], unit=True)
        parent = event["parent_hypothesis_id"]
        if parent is not None:
            if (kind == "imagined" or not isinstance(parent, str) or parent not in seen
                    or seen[parent]["kind"] != "imagined"):
                raise ValueError("parent must reference an earlier imagined hypothesis")
            # A validation must refer to the situation and action it actually
            # tested, rather than use an unrelated hypothesis as a citation.
            hypothesis = seen[parent]
            if hypothesis["situation"] != situation or hypothesis["action"] != event["action"]:
                raise ValueError("feedback cannot validate an unrelated hypothesis")
        seen[ident] = event


def replay_document(document: dict) -> dict:
    """Aggregate recorded, same-scope feedback, excluding imagined hypotheses.

    Observed and simulated records are kept in separate evidence partitions;
    a simulation never creates or validates external-world facts. Replay does
    not update any deployed policy or establish source truth.
    """
    validate_document(document)
    buckets = {"simulated": defaultdict(list), "observed": defaultdict(list)}
    hypotheses = 0
    for event in document["events"]:
        if event["kind"] == "imagined":
            hypotheses += 1
            continue
        key = (event["situation"]["context"], event["action"])
        buckets[event["kind"]][key].append(event["observed_feedback"])
    return {
        "schema_version": SCHEMA_VERSION,
        "hypotheses_excluded": hypotheses,
        "evidence": {kind: [
            {"context": context, "action": action, "observations": len(items),
             **{f"mean_{key}": round(mean(item[key] for item in items), 5)
                for key in ("benefit", "hazard", "utility")}}
            for (context, action), items in sorted(entries.items())]
            for kind, entries in buckets.items()},
    }


def main() -> None:
    parser = ArgumentParser(description="Validate and replay a versioned experience document.")
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        result = replay_document(json.loads(args.path.read_text(encoding="utf-8")))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
