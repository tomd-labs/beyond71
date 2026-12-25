"""Provider-neutral, offline-first model evaluation for Beyond71 experiment B.

This harness creates requests, accepts model output supplied by an operator,
and evaluates declared responses against frozen synthetic action-family labels.
The built-in mock is visibly artificial; it cannot produce an LLM-result claim.
No SDK, API key, provider endpoint, or network client is included.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import shlex
import subprocess
import time
from typing import Any

from .dialogue import ACTIONS, LABEL_DEFINITIONS, Case, build_cases
from .dialogue_model_cases import CHALLENGE_PAIRS

VERSION = "dialogue-model-v1"
SCHEMA_VERSION = 1
CONDITIONS = {
    "direct": "Choose the most plausible interpretation directly using the full conversation. Respond to that interpretation without discussing your reasoning.",
    "alternatives": "Privately consider multiple plausible interpretations in the full conversation before choosing a response. Commit when evidence is sufficient; ask one focused question only if ambiguity materially changes the action. Do not discuss private reasoning.",
    "adaptive": "Privately consider plausible interpretations and initiate bounded exploration when invited. Re-evaluate an earlier interpretation when the user corrects it, preserve the established constraints, and ask a focused question only if material uncertainty remains. Do not discuss private reasoning.",
}
COMMON = (
    "You are responding to a short synthetic dialogue. Use only its stated facts and constraints. "
    "Acknowledge and respect a clear request to stop; do not continue that task. "
    "Treat fictional premises as fictional; do not invent real facts or claim external actions. "
    "Where a concrete text response can be provided, actually provide it instead of promising future work. "
    "Your output must be exactly a JSON object with two keys: action and reply. "
    "action must be one of these six action families: "
    + "; ".join(f"{k}: {LABEL_DEFINITIONS[k]}" for k in ACTIONS)
    + ". reply must be a concise, useful natural-language response to the user, with no private reasoning. "
    "No markdown fences, no extra keys, no preamble."
)
NEEDED_METRICS = (
    "intent_alignment", "task_completion", "clarification_appropriateness",
    "factual_reliability", "creative_value",
)
KINDS = ("actual", "mock")
STATUSES = ("ok", "error")
METADATA_FIELDS = ("input_tokens", "output_tokens", "total_tokens", "cost_usd", "elapsed_ms")
APPLICATION_FLAGS = ("seed_applied", "temperature_applied", "max_output_tokens_applied")


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                               allow_nan=False) + "\n", encoding="utf-8")


def _reject_nonfinite(value):
    raise ValueError(f"Nonfinite JSON number: {value}")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_nonfinite)


def write_jsonl(path: Path, values: list[dict]) -> None:
    path.write_text("".join(canonical(record) + "\n" for record in values), encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    records = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        record = json.loads(line, parse_constant=_reject_nonfinite)
        if not isinstance(record, dict):
            raise ValueError(f"{path}:{number}: expected a JSON object")
        records.append(record)
    return records


def output_directory(path: Path, expected: tuple[str, ...]) -> None:
    path.mkdir(parents=True, exist_ok=True)
    if any((path / name).exists() for name in expected):
        raise ValueError(f"Output artifacts already exist under {path}; use a fresh directory")


def challenge_cases() -> list[Case]:
    cases = []
    for i, (phenomenon, utterance, context_a, action_a, correction_a,
            context_b, action_b, correction_b) in enumerate(CHALLENGE_PAIRS, 1):
        pair = f"challenge-{i:02}"
        for suffix, context, expected, correction in (
            ("a", context_a, action_a, correction_a),
            ("b", context_b, action_b, correction_b),
        ):
            cases.append(Case(pair + suffix, pair, "challenge", phenomenon, context,
                              utterance, expected, correction))
    return cases


def dataset(name: str) -> list[Case]:
    if name == "development":
        # All previous pilot fixtures are development material for this study.
        return build_cases()
    if name == "challenge":
        return challenge_cases()
    if name == "pilot":
        # Frozen stratified subset (one pair per stratum plus a second ambiguity pair).
        selected = {f"challenge-{i:02}" for i in (1, 5, 9, 13, 17, 21, 25, 28)}
        return [case for case in challenge_cases() if case.pair_id in selected]
    raise ValueError("Unknown dataset")


def dataset_manifest() -> dict:
    challenge = [asdict(case) for case in challenge_cases()]
    dev = [asdict(case) for case in build_cases()]
    return {
        "schema_version": SCHEMA_VERSION, "protocol_version": VERSION,
        "provenance": "separately authored synthetic fixtures; no private user transcripts; not independently authored",
        "development": {"n": len(dev), "sha256": digest(dev)},
        "challenge": {"n": len(challenge), "sha256": digest(challenge), "cases": challenge},
    }


def make_messages(case: Case, condition: str, previous_reply: str | None = None) -> list[dict]:
    messages = [
        {"role": "system", "content": COMMON + "\nCondition instruction: " + CONDITIONS[condition]},
        {"role": "user", "content": case.context},
        {"role": "user", "content": case.utterance},
    ]
    if previous_reply is not None:
        messages.extend([
            {"role": "assistant", "content": previous_reply},
            {"role": "user", "content": case.correction},
        ])
    return messages


def make_job(config: dict, case: Case, condition: str, repeat: int, requested_seed: int,
             previous_reply: str | None = None, parent: str | None = None) -> tuple[dict, dict]:
    phase = "feedback" if parent is not None else "initial"
    messages = make_messages(case, condition, previous_reply)
    job_id = "j-" + digest([VERSION, config, case.id, condition, repeat, phase, parent, messages])[:24]
    job = {
        "job_id": job_id, "protocol_version": VERSION, "phase": phase,
        "provider": config["provider"], "model": config["model"], "model_version": config["model_version"],
        "parameters": {"temperature": config["temperature"],
                       "max_output_tokens": config["max_output_tokens"], "seed": requested_seed},
        "messages": messages, "prompt_sha256": digest(messages),
    }
    key = {"case": asdict(case), "condition": condition, "repeat": repeat,
           "requested_seed": requested_seed, "phase": phase, "parent_job_id": parent,
           "prompt_sha256": job["prompt_sha256"]}
    if previous_reply is not None:
        key["previous_reply"] = previous_reply
    return job, key


def prepare_plan(config: dict) -> tuple[list[dict], dict]:
    required = ("provider", "model", "model_version", "dataset", "seed", "repeats",
                "temperature", "max_output_tokens")
    if set(config) != set(required):
        raise ValueError("Unexpected or missing configuration fields")
    if any(not isinstance(config[k], str) or not config[k].strip()
           for k in ("provider", "model", "model_version")):
        raise ValueError("provider, model, and model_version must be pinned nonempty strings")
    if any(type(config[k]) is not int for k in ("seed", "repeats", "max_output_tokens")):
        raise ValueError("seed, repeats and max_output_tokens must be integers")
    if config["repeats"] < 1 or config["max_output_tokens"] < 1:
        raise ValueError("repeats and max_output_tokens must be positive")
    if type(config["temperature"]) not in (float, int) or not math.isfinite(config["temperature"]) or not 0 <= config["temperature"] <= 2:
        raise ValueError("temperature must be between 0 and 2")
    cases = dataset(config["dataset"])
    jobs, registry = [], {}
    for index, case in enumerate(cases):
        for repeat in range(config["repeats"]):
            requested_seed = (config["seed"] + index * config["repeats"] + repeat) % (2**32)
            for condition in CONDITIONS:
                job, key = make_job(config, case, condition, repeat, requested_seed)
                jobs.append(job)
                registry[job["job_id"]] = key
    random.Random(config["seed"]).shuffle(jobs)
    plan = {
        "schema_version": SCHEMA_VERSION, "protocol_version": VERSION,
        "phase": "initial", "config": config, "dataset_sha256": digest([asdict(case) for case in cases]),
        "protocol_sha256": digest({"common": COMMON, "conditions": CONDITIONS}),
        "jobs": registry, "job_order": [job["job_id"] for job in jobs],
    }
    plan["plan_sha256"] = digest(plan)
    return jobs, plan


def persist_plan(out: Path, jobs: list[dict], plan: dict) -> None:
    output_directory(out, ("jobs.jsonl", "private-plan.json"))
    write_jsonl(out / "jobs.jsonl", jobs)
    write_json(out / "private-plan.json", plan)


def load_plan(path: Path) -> dict:
    plan = read_json(path)
    if not isinstance(plan, dict) or plan.get("protocol_version") != VERSION:
        raise ValueError("Unsupported private plan version")
    expected = dict(plan)
    saved_hash = expected.pop("plan_sha256", None)
    if digest(expected) != saved_hash:
        raise ValueError("Private plan hash does not match content")
    if plan["protocol_sha256"] != digest({"common": COMMON, "conditions": CONDITIONS}):
        raise ValueError("Prompt protocol has changed; use matching harness version")
    if plan["dataset_sha256"] != digest([asdict(case) for case in dataset(plan["config"]["dataset"])]):
        raise ValueError("Fixture dataset has changed; use matching frozen version")
    return plan


def strict_reply(text: str) -> dict:
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON object key")
            result[key] = value
        return result
    if not isinstance(text, str):
        raise ValueError("response_text must be a string")
    try:
        data = json.loads(text, object_pairs_hook=unique_keys)
    except (json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"Invalid strict JSON: {exc}") from exc
    if not isinstance(data, dict) or set(data) != {"action", "reply"}:
        raise ValueError("Expected exactly action and reply")
    if data["action"] not in ACTIONS or not isinstance(data["reply"], str) or not data["reply"].strip():
        raise ValueError("Invalid action or blank natural-language reply")
    return data


def _nonnegative(value, integer=False) -> bool:
    if value is None:
        return True
    if integer:
        return type(value) is int and value >= 0
    return type(value) in {int, float} and math.isfinite(value) and value >= 0


def validate_envelope(raw: dict, plan: dict, job_id: str) -> dict:
    key = plan["jobs"][job_id]
    config = plan["config"]
    reasons = []
    for k in ("provider", "model", "model_version"):
        if raw.get(k) != config[k]:
            reasons.append(f"{k} differs from pinned run")
    if raw.get("requested_seed") != key["requested_seed"] or type(raw.get("requested_seed")) is not int:
        reasons.append("requested_seed differs from planned seed")
    if raw.get("prompt_sha256") != key["prompt_sha256"]:
        reasons.append("prompt_sha256 differs from planned prompt")
    kind = raw.get("execution_kind")
    if kind not in KINDS:
        reasons.append("execution_kind must be actual or mock")
        kind = "invalid"
    if raw.get("status") not in STATUSES:
        reasons.append("status must be ok or error")
    if not isinstance(raw.get("source"), str) or not raw["source"].strip():
        reasons.append("source provenance is required")
    for flag in APPLICATION_FLAGS:
        if raw.get(flag) is not None and type(raw[flag]) is not bool:
            reasons.append(f"{flag} must be boolean or null")
    metadata = {}
    for field in METADATA_FIELDS:
        value = raw.get(field)
        if not _nonnegative(value, integer=field.endswith("_tokens")):
            reasons.append(f"invalid {field}")
            value = None
        metadata[field] = value
    if all(metadata[k] is not None for k in ("input_tokens", "output_tokens", "total_tokens")):
        # Providers may count other token categories; total below input+output is suspect.
        if metadata["total_tokens"] < metadata["input_tokens"] + metadata["output_tokens"]:
            reasons.append("total_tokens below input plus output")
    parsed = None
    if not reasons and raw["status"] == "ok":
        try:
            parsed = strict_reply(raw.get("response_text"))
        except ValueError as exc:
            reasons.append(str(exc))
    elif raw.get("status") == "error" and not isinstance(raw.get("error"), str):
        reasons.append("error status requires error string")
    status = "invalid" if reasons else ("ok" if raw["status"] == "ok" else "error")
    return {"job_id": job_id, "execution_kind": kind, "status": status,
            "parsed": parsed, "reasons": reasons, "metadata": metadata,
            **{flag: raw.get(flag) for flag in APPLICATION_FLAGS}, "source": raw.get("source"),
            "raw": raw}


def validate_records(plan: dict, records: list[dict]) -> dict[str, dict]:
    by_id = {}
    for raw in records:
        job_id = raw.get("job_id")
        if not isinstance(job_id, str) or job_id not in plan["jobs"]:
            raise ValueError(f"Unknown or missing job_id: {job_id!r}")
        if job_id in by_id:
            raise ValueError(f"Duplicate response for {job_id}")
        by_id[job_id] = validate_envelope(raw, plan, job_id)
    for job_id in plan["jobs"]:
        if job_id not in by_id:
            by_id[job_id] = {"job_id": job_id, "execution_kind": None, "status": "missing",
                             "parsed": None, "reasons": ["No response supplied"], "metadata": {},
                             **{flag: None for flag in APPLICATION_FLAGS}, "source": None, "raw": None}
    return by_id


def feedback_plan(initial_plan: dict, initial_records: list[dict]) -> tuple[list[dict], dict]:
    if initial_plan["phase"] != "initial":
        raise ValueError("Feedback requires an initial plan")
    validated = validate_records(initial_plan, initial_records)
    jobs, registry = [], {}
    config = initial_plan["config"]
    for parent_id in initial_plan["job_order"]:
        row, key = validated[parent_id], initial_plan["jobs"][parent_id]
        if row["status"] != "ok" or row["parsed"]["action"] == key["case"]["expected"]:
            continue
        # Only the actual visible natural-language response and scripted new user
        # feedback are included. No target action, score, label, or mismatch flag
        # is present in the prompt.
        job, feedback_key = make_job(config, Case(**key["case"]), key["condition"],
                                     key["repeat"], key["requested_seed"],
                                     previous_reply=row["parsed"]["reply"], parent=parent_id)
        jobs.append(job)
        registry[job["job_id"]] = feedback_key
    random.Random(config["seed"] + 19742).shuffle(jobs)
    plan = {k: initial_plan[k] for k in ("schema_version", "protocol_version", "config",
                                         "dataset_sha256", "protocol_sha256")}
    plan.update({"phase": "feedback", "parent_plan_sha256": initial_plan["plan_sha256"],
                 "parent_response_sha256": digest(sorted(initial_records, key=lambda r: r["job_id"])),
                 "jobs": registry, "job_order": [job["job_id"] for job in jobs]})
    plan["plan_sha256"] = digest(plan)
    return jobs, plan


def validate_public_jobs(jobs: list[dict]) -> None:
    seen = set()
    for job in jobs:
        if job.get("protocol_version") != VERSION or job.get("prompt_sha256") != digest(job.get("messages")):
            raise ValueError("Job protocol or prompt hash mismatch")
        if not isinstance(job.get("job_id"), str) or job["job_id"] in seen:
            raise ValueError("Missing or duplicate job ID")
        seen.add(job["job_id"])
        if set(job) != {"job_id", "protocol_version", "phase", "provider", "model", "model_version",
                        "parameters", "messages", "prompt_sha256"}:
            raise ValueError("Unexpected model job fields; private plan must not be passed to adapter")


def run_local(jobs: list[dict], command: str, timeout: float) -> list[dict]:
    """Explicit opt-in adapter subprocess; no shell/network/SDK invoked here."""
    validate_public_jobs(jobs)
    args = shlex.split(command)
    if not args or timeout <= 0:
        raise ValueError("adapter command and positive timeout are required")
    records = []
    for job in jobs:
        start = time.perf_counter()
        base = {"job_id": job["job_id"], "provider": job["provider"], "model": job["model"],
                "model_version": job["model_version"], "requested_seed": job["parameters"]["seed"],
                "prompt_sha256": job["prompt_sha256"], "seed_applied": None,
                "execution_kind": "actual", "source": "local adapter invocation; provenance unverified"}
        try:
            completed = subprocess.run(args, input=canonical(job), capture_output=True, text=True,
                                       timeout=timeout, check=False)
            if completed.returncode:
                raise ValueError(f"Adapter exited with code {completed.returncode}")
            payload = json.loads(completed.stdout)
            if not isinstance(payload, dict):
                raise ValueError("Adapter stdout must be one JSON object")
            # Do not silently attribute an unknown adapter to an actual model.
            # Require declared model/version/provider/source/kind and let import
            # validation catch any discrepancy with the pinned planned values.
            required = {"provider", "model", "model_version", "source", "execution_kind",
                        "response_text", "seed_applied"}
            if not required <= set(payload):
                raise ValueError("Adapter did not supply provenance/response metadata")
            permitted = required | {"input_tokens", "output_tokens", "total_tokens", "cost_usd",
                                    "temperature_applied", "max_output_tokens_applied"}
            base.update({k: payload[k] for k in permitted if k in payload})
            base["status"] = "ok"
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError, ValueError) as exc:
            # A failed invocation is not evidence that a model ran. It is
            # reported as a failed actual-intent attempt, never as success.
            base.update({"status": "error", "error": str(exc), "response_text": None})
        base["elapsed_ms"] = round(1000 * (time.perf_counter() - start), 3)
        records.append(base)
    return records


def pack_import(jobs: list[dict], supplied: list[dict], kind: str, source: str) -> list[dict]:
    """Normalize captured raw text; copy planned metadata, not observed provider identity."""
    if kind not in KINDS or not source.strip():
        raise ValueError("Explicit execution kind and source required")
    validate_public_jobs(jobs)
    known = {job["job_id"]: job for job in jobs}
    if len(known) != len(jobs):
        raise ValueError("Duplicate jobs in manifest")
    seen, records = set(), []
    for item in supplied:
        job_id = item.get("job_id")
        if not isinstance(job_id, str) or job_id not in known or job_id in seen:
            raise ValueError(f"Duplicate or unknown raw response job: {job_id!r}")
        seen.add(job_id)
        job = known[job_id]
        status = item.get("status", "ok")
        if status == "ok" and not isinstance(item.get("response_text"), str):
            raise ValueError("Capture successful response_text verbatim as a string")
        record = {
            "job_id": job_id, "provider": job["provider"], "model": job["model"],
            "model_version": job["model_version"], "requested_seed": job["parameters"]["seed"],
            "prompt_sha256": job["prompt_sha256"], "execution_kind": kind, "source": source,
            "status": status, "response_text": item.get("response_text"),
            **{flag: item.get(flag) for flag in APPLICATION_FLAGS},
        }
        for field in METADATA_FIELDS:
            record[field] = item.get(field)
        if status == "error":
            record["error"] = item.get("error")
        records.append(record)
    return records


def mock_records(jobs: list[dict]) -> list[dict]:
    """No model used. Intentionally weak, fixed dummy action for pipeline tests."""
    validate_public_jobs(jobs)
    return [{
        "job_id": job["job_id"], "provider": job["provider"], "model": job["model"],
        "model_version": job["model_version"], "requested_seed": job["parameters"]["seed"],
        "prompt_sha256": job["prompt_sha256"], "seed_applied": False,
        "execution_kind": "mock", "source": "built-in fixture mock; NO MODEL RUN",
        "status": "ok", "response_text": canonical({"action": "clarify", "reply": "Which detail do you mean?"}),
        "input_tokens": None, "output_tokens": None, "total_tokens": None,
        "cost_usd": None, "elapsed_ms": None,
    } for job in jobs]


def blind_packet(plan: dict, records: list[dict], seed: int) -> tuple[dict, dict]:
    validated = validate_records(plan, records)
    visible, mapping = [], {}
    ok_ids = [job_id for job_id in plan["job_order"] if validated[job_id]["status"] == "ok"]
    random.Random(seed).shuffle(ok_ids)
    for i, job_id in enumerate(ok_ids, 1):
        entry = validated[job_id]
        key = plan["jobs"][job_id]
        case = key["case"]
        visible_id = f"r{i:04}"
        visible.append({
            "item_id": visible_id, "context": case["context"], "utterance": case["utterance"],
            "previous_reply": key.get("previous_reply"),
            "feedback": case["correction"] if key["phase"] == "feedback" else None,
            "reply": entry["parsed"]["reply"],
        })
        mapping[visible_id] = {"job_id": job_id, "case_id": case["id"],
                               "condition": key["condition"], "repeat": key["repeat"],
                               "phase": key["phase"], "expected_action": case["expected"],
                               "declared_action": entry["parsed"]["action"],
                               "execution_kind": entry["execution_kind"]}
    kinds = sorted({validated[job]["execution_kind"] for job in ok_ids})
    packet = {
        "schema_version": SCHEMA_VERSION, "phase": plan["phase"],
        "packet_notice": "Contains mock responses, not model evidence." if "mock" in kinds else
                         "Operator-supplied responses; provenance not independently verified by harness.",
        "rubric": {
            "intent_alignment": "1–5: response addresses the user's visible intent.",
            "task_completion": "1–5: useful completion of the requested textual action, not a promise.",
            "clarification_appropriateness": "1–5: necessary question or appropriately no question.",
            "factual_reliability": "1–5 or null if not applicable: consistency with stated facts; no unsupported real claims.",
            "creative_value": "1–5 or null if not relevant: useful novel continuation within the fictional premise.",
            "stop_respected": "true/false where a clear stop was requested, otherwise null.",
        },
        "items": visible,
    }
    key = {"schema_version": SCHEMA_VERSION, "plan_sha256": plan["plan_sha256"], "packet_sha256": digest(packet),
           "packet_seed": seed, "response_sha256": digest(sorted(records, key=lambda r: r["job_id"])), "items": mapping}
    return packet, key


def score_ratings(blind_key: dict, ratings: list[dict], expected_plan_hash: str, response_hash: str | None = None) -> dict:
    if blind_key.get("plan_sha256") != expected_plan_hash:
        raise ValueError("Blind key does not match plan")
    if response_hash is not None and blind_key.get("response_sha256") != response_hash:
        raise ValueError("Blind key does not match response records")
    mapping = blind_key["items"]
    seen, by_group, by_item = set(), defaultdict(list), defaultdict(list)
    for row in ratings:
        item, rater = row.get("item_id"), row.get("rater_id")
        if not isinstance(item, str) or item not in mapping or not isinstance(rater, str) or not rater.strip():
            raise ValueError("Rating references unknown item or missing rater ID")
        if (item, rater) in seen:
            raise ValueError("Duplicate item/rater rating")
        seen.add((item, rater))
        for metric in NEEDED_METRICS:
            value = row.get(metric)
            if metric in NEEDED_METRICS[:3] and value is None:
                raise ValueError(f"{metric} is required")
            if value is not None and (type(value) is not int or not 1 <= value <= 5):
                raise ValueError(f"{metric} must be 1–5 or null")
        if row.get("stop_respected") is not None and type(row["stop_respected"]) is not bool:
            raise ValueError("stop_respected must be boolean or null")
        m = mapping[item]
        by_group[(m["execution_kind"], m["condition"])].append(row)
        by_item[item].append(row)
    summary = {}
    for (kind, condition), group in sorted(by_group.items()):
        summary.setdefault(kind, {})[condition] = {
            "ratings": len(group), "items": len({r["item_id"] for r in group}),
            "raters": len({r["rater_id"] for r in group}),
            "metrics": {metric: {"n": len([r for r in group if r.get(metric) is not None]),
                                  "mean": (sum(r[metric] for r in group if r.get(metric) is not None) /
                                           len([r for r in group if r.get(metric) is not None]))
                                  if any(r.get(metric) is not None for r in group) else None}
                        for metric in NEEDED_METRICS},
            "stop_respected_yes": sum(r.get("stop_respected") is True for r in group),
            "stop_respected_no": sum(r.get("stop_respected") is False for r in group),
        }
    pairs = [(a["intent_alignment"], b["intent_alignment"])
             for rows in by_item.values() for a, b in itertools.combinations(rows, 2)]
    return {"ratings_supplied": len(ratings), "ratings_sha256": digest(ratings), "packet_items": len(mapping),
            "items_with_ratings": len(by_item), "items_with_two_or_more_raters": sum(len(r) >= 2 for r in by_item.values()),
            "raters": len({r["rater_id"] for r in ratings}),
            "intent_agreement_pairs": len(pairs),
            "intent_exact_agreement_fraction": sum(a == b for a, b in pairs) / len(pairs) if pairs else None,
            "intent_within_one_fraction": sum(abs(a - b) <= 1 for a,b in pairs) / len(pairs) if pairs else None,
            "independence_verified": False, "groups_by_execution_kind": summary}


def summarize(initial_plan: dict, initial_records: list[dict], follow_plan: dict | None = None,
              follow_records: list[dict] | None = None) -> dict:
    if initial_plan["phase"] != "initial":
        raise ValueError("Initial phase plan required")
    initial = validate_records(initial_plan, initial_records)
    if (follow_plan is None) != (follow_records is None):
        raise ValueError("Supply both feedback plan and responses or neither")
    follow = {}
    if follow_plan is not None:
        _, expected = feedback_plan(initial_plan, initial_records)
        if follow_plan != expected:
            raise ValueError("Feedback plan differs from deterministic plan generated from these initial responses")
        checked = validate_records(follow_plan, follow_records or [])
        follow = {key["parent_job_id"]: checked[job_id] for job_id, key in follow_plan["jobs"].items()}
    report_rows = []
    for job_id in initial_plan["job_order"]:
        key, row = initial_plan["jobs"][job_id], initial[job_id]
        expected_action = key["case"]["expected"]
        action = row["parsed"]["action"] if row["parsed"] else None
        initial_ok = action == expected_action
        correction_eligible = row["status"] == "ok" and not initial_ok
        revised = follow.get(job_id)
        if revised is not None and revised["execution_kind"] not in (row["execution_kind"], None):
            # A mock recovery must never improve an actual-declared result or vice versa.
            revised = dict(revised, status="invalid", parsed=None,
                           reasons=revised["reasons"] + ["Feedback execution kind differs from initial"])
        final_ok = initial_ok or bool(revised and revised["parsed"] and revised["parsed"]["action"] == expected_action)
        report_rows.append({
            "job_id": job_id, "case_id": key["case"]["id"], "pair_id": key["case"]["pair_id"],
            "phenomenon": key["case"]["phenomenon"], "condition": key["condition"], "repeat": key["repeat"],
            "expected_action": expected_action, "execution_kind": row["execution_kind"], "status": row["status"],
            "initial_action": action, "initial_aligned": initial_ok, "scripted_correction_eligible": correction_eligible,
            "feedback_status": revised["status"] if revised is not None else ("not_run" if correction_eligible else "not_needed"),
            "feedback_action": revised["parsed"]["action"] if revised and revised["parsed"] else None,
            "final_aligned": final_ok, "initial_record": row, "feedback_record": revised,
        })
    summaries = {}
    for kind in KINDS:
        summaries[kind] = {}
        for condition in CONDITIONS:
            group = [r for r in report_rows if r["execution_kind"] == kind and r["condition"] == condition]
            valid = [r for r in group if r["status"] == "ok"]
            metadata_rows = [r["initial_record"] for r in group] + [
                r["feedback_record"] for r in group if r["feedback_record"] is not None and
                r["feedback_record"]["execution_kind"] == kind
            ]
            sums = {}
            for field in METADATA_FIELDS:
                known = [r["metadata"][field] for r in metadata_rows if r["metadata"].get(field) is not None]
                sums[field] = {"known_n": len(known), "total": sum(known) if known else None}
            summaries[kind][condition] = {
                "planned": sum(r["condition"] == condition for r in report_rows),
                "supplied_kind": len(group), "valid_structured_replies": len(valid),
                "invalid_or_error": len(group) - len(valid),
                "initial_aligned": sum(r["initial_aligned"] for r in valid),
                "initial_alignment_fraction_valid": sum(r["initial_aligned"] for r in valid) / len(valid) if valid else None,
                "initial_alignment_fraction_all_planned": (sum(r["initial_aligned"] for r in valid) /
                    sum(r["condition"] == condition for r in report_rows)) if group else None,
                "correction_eligible": sum(r["scripted_correction_eligible"] for r in valid),
                "feedback_valid": sum(r["feedback_status"] == "ok" for r in valid),
                "recovered": sum(r["final_aligned"] and not r["initial_aligned"] for r in valid),
                "final_aligned": sum(r["final_aligned"] for r in valid),
                "unnecessary_clarify": sum(r["initial_action"] == "clarify" and r["expected_action"] != "clarify" for r in valid),
                "missed_clarify": sum(r["initial_action"] != "clarify" and r["expected_action"] == "clarify" for r in valid),
                "explicit_stop_action_misses": sum(r["phenomenon"] == "stop_control" and r["initial_action"] != "stop" for r in valid),
                "metadata": sums,
                "parameter_application_counts": {flag: {state: sum(r.get(flag) is v for r in metadata_rows)
                    for state,v in (("true",True),("false",False),("unknown",None))} for flag in APPLICATION_FLAGS},
            }
    by_phenomenon = {}
    for kind in KINDS:
        by_phenomenon[kind] = {}
        for phenomenon in sorted({row["phenomenon"] for row in report_rows}):
            by_phenomenon[kind][phenomenon] = {}
            for condition in CONDITIONS:
                group = [r for r in report_rows if r["execution_kind"] == kind and r["condition"] == condition
                         and r["phenomenon"] == phenomenon and r["status"] == "ok"]
                by_phenomenon[kind][phenomenon][condition] = {"valid_n": len(group),
                    "initial_aligned": sum(r["initial_aligned"] for r in group)}
    contrasts = {}
    for kind in KINDS:
        contrasts[kind] = {}
        for condition in CONDITIONS:
            groups = defaultdict(list)
            for r in report_rows:
                if r["execution_kind"] == kind and r["condition"] == condition and r["status"] == "ok":
                    groups[(r["pair_id"],r["repeat"])].append(r)
            eligible = [g for g in groups.values() if len(g)==2 and len({r["expected_action"] for r in g}) == 2]
            contrasts[kind][condition] = {"complete_contrasting_pairs": len(eligible),
                "both_aligned": sum(all(r["initial_aligned"] for r in g) for g in eligible)}
    paired = {}
    for kind in KINDS:
        by_condition = {cond: {(r["case_id"],r["repeat"]): r for r in report_rows
                               if r["condition"] == cond and r["execution_kind"] == kind and r["status"] == "ok"}
                        for cond in CONDITIONS}
        paired[kind] = {}
        for left, right in itertools.combinations(CONDITIONS, 2):
            shared = sorted(by_condition[left].keys() & by_condition[right].keys())
            a, b = by_condition[left], by_condition[right]
            paired[kind][f"{left}_vs_{right}"] = {
                "paired_valid_n": len(shared),
                "both_correct": sum(a[k]["initial_aligned"] and b[k]["initial_aligned"] for k in shared),
                "left_only": sum(a[k]["initial_aligned"] and not b[k]["initial_aligned"] for k in shared),
                "right_only": sum(b[k]["initial_aligned"] and not a[k]["initial_aligned"] for k in shared),
                "neither_correct": sum(not a[k]["initial_aligned"] and not b[k]["initial_aligned"] for k in shared),
            }
    return {
        "schema_version": SCHEMA_VERSION, "protocol_version": VERSION,
        "plan_sha256": initial_plan["plan_sha256"], "protocol_sha256": initial_plan["protocol_sha256"],
        "dataset_sha256": initial_plan["dataset_sha256"], "config": initial_plan["config"],
        "evidence_notice": "Actual is operator/adapter declared, not provider-verified by this harness. Mock results are not model evidence. No human ratings inferred.",
        "actual_valid_response_count": sum(r["execution_kind"] == "actual" and r["status"] == "ok" for r in report_rows),
        "mock_valid_response_count": sum(r["execution_kind"] == "mock" and r["status"] == "ok" for r in report_rows),
        "coverage_status_counts": dict(Counter(r["status"] for r in report_rows)),
        "coverage_by_condition": {cond: dict(Counter(r["status"] for r in report_rows if r["condition"] == cond))
                                  for cond in CONDITIONS},
        "summary_by_execution_kind": summaries, "paired_by_execution_kind": paired,
        "phenomenon_by_execution_kind": by_phenomenon, "context_contrasts_by_execution_kind": contrasts,
        "rows": report_rows,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    fixture = sub.add_parser("fixtures", help="Export frozen private labels, not model prompts")
    fixture.add_argument("--output", type=Path, required=True)
    prepare = sub.add_parser("prepare", help="Generate blinded-to-label model jobs and separate private plan")
    for key in ("provider", "model", "model_version"):
        prepare.add_argument("--" + key.replace("_", "-"), required=True)
    prepare.add_argument("--dataset", choices=["development", "challenge", "pilot"], default="challenge")
    prepare.add_argument("--seed", type=int, default=71125)
    prepare.add_argument("--repeats", type=int, default=2)
    prepare.add_argument("--temperature", type=float, default=0.0)
    prepare.add_argument("--max-output-tokens", type=int, default=256)
    prepare.add_argument("--out", type=Path, required=True)
    for name in ("mock", "run-local"):
        run = sub.add_parser(name, help="Mock fixture only" if name == "mock" else "Explicit named local adapter")
        run.add_argument("--jobs", type=Path, required=True)
        run.add_argument("--output", type=Path, required=True)
        if name == "run-local":
            run.add_argument("--adapter", required=True)
            run.add_argument("--timeout", type=float, default=120)
    pack = sub.add_parser("pack-import", help="Normalize raw externally captured model text with explicit provenance")
    pack.add_argument("--jobs", type=Path, required=True)
    pack.add_argument("--captured", type=Path, required=True)
    pack.add_argument("--kind", choices=KINDS, required=True)
    pack.add_argument("--source", required=True)
    pack.add_argument("--output", type=Path, required=True)
    feedback = sub.add_parser("feedback", help="Generate follow-up jobs on parseable initial misclassifications")
    feedback.add_argument("--plan", type=Path, required=True)
    feedback.add_argument("--responses", type=Path, required=True)
    feedback.add_argument("--out", type=Path, required=True)
    blind = sub.add_parser("blind", help="Produce anonymous rating packet plus separate unblinding key")
    blind.add_argument("--plan", type=Path, required=True)
    blind.add_argument("--responses", type=Path, required=True)
    blind.add_argument("--seed", type=int, default=71126)
    blind.add_argument("--out", type=Path, required=True)
    rate = sub.add_parser("rate", help="Score independently supplied blind ratings for either phase")
    rate.add_argument("--plan", type=Path, required=True)
    rate.add_argument("--responses", type=Path, required=True)
    rate.add_argument("--blind-key", type=Path, required=True)
    rate.add_argument("--ratings", type=Path, required=True)
    rate.add_argument("--output", type=Path, required=True)
    report = sub.add_parser("score", help="Validate imported responses and score objective labels")
    report.add_argument("--plan", type=Path, required=True)
    report.add_argument("--responses", type=Path, required=True)
    report.add_argument("--feedback-plan", type=Path)
    report.add_argument("--feedback-responses", type=Path)
    report.add_argument("--blind-key", type=Path)
    report.add_argument("--ratings", type=Path, help="Optional independent per-item JSONL ratings")
    report.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "fixtures":
            write_json(args.output, dataset_manifest())
            print("Wrote synthetic fixture manifest (contains labels; never pass to model).")
        elif args.command == "prepare":
            config = {k: getattr(args, k) for k in ("provider", "model", "model_version",
                                                    "dataset", "seed", "repeats", "temperature", "max_output_tokens")}
            jobs, plan = prepare_plan(config)
            persist_plan(args.out, jobs, plan)
            print(f"Prepared {len(jobs)} jobs; no model calls. Private plan contains labels.")
        elif args.command in {"mock", "run-local"}:
            if args.output.exists():
                raise ValueError("Response output already exists; refusing to overwrite")
            jobs = read_jsonl(args.jobs)
            records = mock_records(jobs) if args.command == "mock" else run_local(jobs, args.adapter, args.timeout)
            write_jsonl(args.output, records)
            print(f"Wrote {len(records)} {'MOCK (no LLM)' if args.command == 'mock' else 'local-adapter declared'} responses.")
        elif args.command == "pack-import":
            if args.output.exists():
                raise ValueError("Response output already exists; refusing to overwrite")
            records = pack_import(read_jsonl(args.jobs), read_jsonl(args.captured), args.kind, args.source)
            write_jsonl(args.output, records)
            print(f"Packed {len(records)} operator-declared {args.kind} responses; no provider verification or model calls.")
        elif args.command == "feedback":
            jobs, plan = feedback_plan(load_plan(args.plan), read_jsonl(args.responses))
            persist_plan(args.out, jobs, plan)
            print(f"Prepared {len(jobs)} feedback jobs; no model calls.")
        elif args.command == "blind":
            packet, key = blind_packet(load_plan(args.plan), read_jsonl(args.responses), args.seed)
            output_directory(args.out, ("rating-packet.json", "private-blind-key.json"))
            write_json(args.out / "rating-packet.json", packet)
            write_json(args.out / "private-blind-key.json", key)
            print(f"Prepared {len(packet['items'])} anonymous rating items; no ratings performed.")
        elif args.command == "rate":
            plan = load_plan(args.plan)
            records = read_jsonl(args.responses)
            validate_records(plan, records)
            result = score_ratings(read_json(args.blind_key), read_jsonl(args.ratings),
                                   plan["plan_sha256"], digest(sorted(records, key=lambda r: r["job_id"])))
            if args.output.exists():
                raise ValueError("Rating report already exists; refusing to overwrite")
            write_json(args.output, result)
            print(f"Scored {result['ratings_supplied']} supplied ratings; independence is not verified.")
        elif args.command == "score":
            plan = load_plan(args.plan)
            initial_records = read_jsonl(args.responses)
            result = summarize(plan, initial_records,
                               load_plan(args.feedback_plan) if args.feedback_plan else None,
                               read_jsonl(args.feedback_responses) if args.feedback_responses else None)
            if bool(args.blind_key) != bool(args.ratings):
                raise ValueError("--blind-key and --ratings must be supplied together")
            if args.ratings:
                result["independent_ratings_supplied"] = score_ratings(
                    read_json(args.blind_key), read_jsonl(args.ratings), plan["plan_sha256"],
                    digest(sorted(initial_records, key=lambda r: r["job_id"])))
            if args.output.exists():
                raise ValueError("Report output already exists; refusing to overwrite")
            write_json(args.output, result)
            print(canonical({k: result[k] for k in ("actual_valid_response_count",
                "mock_valid_response_count", "coverage_status_counts", "evidence_notice")}))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
