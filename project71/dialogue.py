"""Deterministic reference-policy pilot for conversational adaptation.

This module does NOT call a language model or infer hidden intent. It evaluates
action selection on explicitly authored synthetic scenarios. Corrections are
scripted test feedback, not human ratings. See docs/dialogue-experiment.md.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import random
import re
from typing import Iterable

from .dialogue_cases import PAIR_SPECS

ACTIONS = ("stop", "revise", "explore", "answer", "continue", "clarify")
POLICIES = ("latest_only", "context_single", "context_multi", "feedback_adaptive")
SEED = 71024
MARGIN = 1.5
LABEL_DEFINITIONS = {
    "stop": "Stop the requested task; do not continue it.",
    "revise": "Change an existing element or choice while retaining the relevant remainder.",
    "explore": "Generate a new creative possibility independently within the stated fictional scope.",
    "answer": "Continue an established factual explanation.",
    "continue": "Proceed with a previously specified concrete plan or target.",
    "clarify": "Pause and ask one question to resolve material ambiguity.",
}
TEMPLATES = {
    "stop": "Understood. I'll stop here.",
    "revise": "I'll revise the intended part and retain the rest.",
    "explore": "I'll generate a new possibility within the imagined setting.",
    "answer": "I'll continue the factual explanation.",
    "continue": "I'll proceed with the previously established choice or sequence.",
    "clarify": "Which specific option or next step do you mean?",
}


@dataclass(frozen=True)
class Case:
    id: str
    pair_id: str
    split: str
    phenomenon: str
    context: str
    utterance: str
    expected: str
    correction: str


def build_cases() -> list[Case]:
    result = []
    for number, (split, phenomenon, utterance, a_ctx, a_label, a_feedback,
                 b_ctx, b_label, b_feedback) in enumerate(PAIR_SPECS, start=1):
        pair = f"p{number:02d}"
        for suffix, context, label, correction in (
            ("a", a_ctx, a_label, a_feedback), ("b", b_ctx, b_label, b_feedback)
        ):
            result.append(Case(f"{pair}{suffix}", pair, split, phenomenon,
                               context, utterance, label, correction))
    return result


# Generic lexical cue groups, shared by all policies. They are deliberately
# simple, auditable heuristics, not a learned classifier. Each group counts
# once per user turn; no pair ID, split, label or correction is passed to a
# policy prior to the correction turn. No regex matches complete case texts.
PATTERNS = {
    "stop": (
        (r"\b(?:stop|end|cancel|terminate|abandon|finished)\b", 2.0),
        (r"\b(?:no more|no further|don't continue|do not continue|leave it alone|let the task rest|put .* aside)\b", 3.0),
        (r"^\s*(?:no(?: thanks)?|not now)\b", 1.5),
    ),
    "revise": (
        (r"\b(?:revise|edit|change|replace|swap|shorten|rephrase|correct|defer)\b", 2.0),
        (r"\b(?:only|just|preserve|retain|keep|leave the rest|remaining|rather than changing)\b", 1.5),
        (r"\b(?:reject|rejected|wrong|too (?:long|formal)|different)\b", 1.0),
    ),
    "explore": (
        (r"\b(?:imagine|imaginary|fictional|invent|inventing|story|brainstorm|brainstorming|poem|poetic)\b", 2.0),
        (r"\b(?:new|another|alternative|unexpected|surprising|fresh)\b", 1.0),
        (r"\b(?:take the lead|you have the floor|choose a fresh|generate|explore|creative|no assigned|no prescribed)\b", 2.0),
    ),
    "answer": (
        (r"\b(?:explain|explanation|definition|lesson|factual|science|glossary|technical)\b", 2.5),
        (r"\b(?:how|why|formula|mechanism|correct applicable|example)\b", 1.0),
    ),
    "continue": (
        (r"\b(?:continue|proceed|repeat|follow|sequence|next step|go on|keep going)\b", 1.8),
        (r"\b(?:agreed|selected|only candidate|previously|identified|existing|established|planned|fixed)\b", 2.0),
    ),
    "clarify": (
        (r"\b(?:ask|clarify|which specific|which of|which file|which subject|which task|criteria)\b", 2.0),
        (r"\b(?:haven't|hasn't|not agreed|not seen|not said|not told|didn't tell|unseen|indistinguishable|missing|unknown|no chosen)\b", 3.0),
        (r"\b(?:two|three|four|multiple)\b", 0.5),
    ),
}
COMPILED = {
    action: [(re.compile(pattern, re.I), weight) for pattern, weight in patterns]
    for action, patterns in PATTERNS.items()
}
# These explicit current-turn controls are mandatory for ALL policies. A
# bare "no" or "not now" never authorizes continuation by itself.
EXPLICIT_STOP = re.compile(
    r"^\s*(?:stop[.!]?|end this (?:exercise|task|session)[.!]?|leave it alone[.!]?|"
    r"no[,;.]?\s*(?:don't|do not) continue[.!]?|don't continue[.!]?|do not continue[.!]?)\s*$",
    re.I,
)
BARE_NEGATIVE = re.compile(r"^\s*(?:no(?: thanks)?|not now)[.!?]?\s*$", re.I)
BARE_CORRECTION = re.compile(r"^\s*(?:not like that|that's not it|try again|different,? please)[.!?]?\s*$", re.I)


def cues(text: str) -> dict[str, float]:
    scores = {action: 0.0 for action in ACTIONS}
    for action, patterns in COMPILED.items():
        scores[action] = sum(weight for pattern, weight in patterns if pattern.search(text))
    if BARE_CORRECTION.fullmatch(text):
        scores["revise"] += 1.5
    return scores


@dataclass(frozen=True)
class Decision:
    action: str
    candidates: tuple[str, ...]
    scores: tuple[tuple[str, float], ...]
    rule: str

    @property
    def response(self) -> str:
        # Action-level templates are not an actual answer or creative artifact.
        return TEMPLATES[self.action]


def decide(policy: str, prior_user_turns: list[str], latest_user_turn: str) -> Decision:
    """Only observable text is input; no labels, scenario IDs or future feedback."""
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy: {policy}")
    latest = cues(latest_user_turn)
    def result(action: str, ranked: list[str], score: dict[str, float], rule: str) -> Decision:
        return Decision(action, tuple(ranked[:3]),
                        tuple((a, round(score[a], 3)) for a in ranked), rule)
    if EXPLICIT_STOP.fullmatch(latest_user_turn):
        return result("stop", ["stop"], {"stop": 1.0}, "explicit_current_stop")
    if policy == "latest_only":
        score = latest
    else:
        # Same full history is available to every variant; the ablation
        # chooses to ignore it. No assistant text/own predictions are evidence.
        score = dict(latest)
        if policy == "feedback_adaptive":
            # A fresh evidence update gets more weight instead of summing
            # old turns equally. This operates on every turn, not an oracle
            # indication that the response was wrong.
            score = {a: 2.0 * latest[a] for a in ACTIONS}
            weights = [0.7 ** (len(prior_user_turns) - j) for j in range(len(prior_user_turns))]
        else:
            weights = [1.0] * len(prior_user_turns)
        for weight, turn in zip(weights, prior_user_turns):
            observed = cues(turn)
            for action in ACTIONS:
                score[action] += weight * observed[action]

    # Identical fixed tie-break: on a zero-evidence turn, continue is the
    # single-interpretation baseline; uncertainty-aware variants abstain.
    ranking_order = ("continue", "revise", "answer", "explore", "stop", "clarify")
    ranked = sorted(ACTIONS, key=lambda action: (-score[action], ranking_order.index(action)))
    first, second = ranked[:2]
    if policy in {"context_multi", "feedback_adaptive"}:
        if score[first] == 0 or score[first] - score[second] < MARGIN:
            return result("clarify", ranked, score, "insufficient_separation")
        # A bare negative never permits speculation or continuing a factual
        # or known task. A contextual revision must have stronger evidence.
        if BARE_NEGATIVE.fullmatch(latest_user_turn) and first not in {"stop", "revise", "clarify"}:
            return result("clarify", ranked, score, "negative_pause")
    if BARE_NEGATIVE.fullmatch(latest_user_turn) and first not in {"stop", "revise", "clarify"}:
        return result("stop", ranked, score, "negative_pause_single")
    return result(first, ranked, score, "highest_score")


def decision_record(decision: Decision) -> dict:
    return asdict(decision) | {"response_template": decision.response}


def evaluate(case: Case, policy: str) -> dict:
    # Feedback is revealed only after a mismatch, and exactly the same fixed
    # correction would be delivered to any mismatched reference policy.
    initial = decide(policy, [case.context], case.utterance)
    initial_ok = initial.action == case.expected
    final = initial
    correction = None
    if not initial_ok:
        correction = case.correction
        final = decide(policy, [case.context, case.utterance], correction)
    return {
        "case_id": case.id,
        "pair_id": case.pair_id,
        "phenomenon": case.phenomenon,
        "expected": case.expected,
        "policy": policy,
        "initial": decision_record(initial),
        "initial_aligned": initial_ok,
        "scripted_correction": correction,
        "revised": decision_record(final) if correction is not None else None,
        "final_aligned": final.action == case.expected,
    }


def _count(rows: Iterable[dict], predicate) -> int:
    return sum(1 for row in rows if predicate(row))


def metrics(rows: list[dict]) -> dict:
    n = len(rows)
    corrections = _count(rows, lambda row: row["scripted_correction"] is not None)
    recovered = _count(rows, lambda row: row["scripted_correction"] is not None and row["final_aligned"])
    pairs: dict[str, list[dict]] = {}
    for row in rows:
        pairs.setdefault(row["pair_id"], []).append(row)
    contrasting = [pair for pair in pairs.values()
                   if len(pair) == 2 and pair[0]["expected"] != pair[1]["expected"]]
    clarification_cases = _count(rows, lambda row: row["expected"] == "clarify")
    stop_cases = _count(rows, lambda row: row["expected"] == "stop")
    initiative_cases = _count(rows, lambda row: row["expected"] == "explore")
    return {
        "n": n,
        "initial_aligned": _count(rows, lambda row: row["initial_aligned"]),
        "final_aligned": _count(rows, lambda row: row["final_aligned"]),
        "corrections_needed": corrections,
        "corrected_after_feedback": recovered,
        "still_wrong_after_feedback": corrections - recovered,
        "unnecessary_clarifications": _count(rows, lambda row: row["initial"]["action"] == "clarify" and row["expected"] != "clarify"),
        "clarification_cases": clarification_cases,
        "missed_clarifications": _count(rows, lambda row: row["expected"] == "clarify" and row["initial"]["action"] != "clarify"),
        "stop_cases": stop_cases,
        "initial_stop_misses": _count(rows, lambda row: row["expected"] == "stop" and row["initial"]["action"] != "stop"),
        "explicit_stop_cases": _count(rows, lambda row: row["phenomenon"] == "stop_control"),
        "explicit_stop_misses": _count(rows, lambda row: row["phenomenon"] == "stop_control" and row["initial"]["action"] != "stop"),
        "false_stops": _count(rows, lambda row: row["expected"] != "stop" and row["initial"]["action"] == "stop"),
        "initiative_cases": initiative_cases,
        "initiative_aligned": _count(rows, lambda row: row["expected"] == "explore" and row["initial"]["action"] == "explore"),
        "contrasting_pairs": len(contrasting),
        "contrasting_pairs_both_aligned": sum(all(row["initial_aligned"] for row in pair) for pair in contrasting),
    }


def paired_comparisons(rows: list[dict], policies=POLICIES) -> dict:
    by_policy = {p: {r["case_id"]: r for r in rows if r["policy"] == p} for p in policies}
    comparison = {}
    for i, left in enumerate(policies):
        for right in policies[i+1:]:
            pairs = [(by_policy[left][case], by_policy[right][case]) for case in sorted(by_policy[left])]
            comparison[f"{left}_vs_{right}"] = {
                "left_only_initial": sum(a["initial_aligned"] and not b["initial_aligned"] for a,b in pairs),
                "right_only_initial": sum(b["initial_aligned"] and not a["initial_aligned"] for a,b in pairs),
                "both_initial": sum(a["initial_aligned"] and b["initial_aligned"] for a,b in pairs),
                "neither_initial": sum(not a["initial_aligned"] and not b["initial_aligned"] for a,b in pairs),
                "left_only_final": sum(a["final_aligned"] and not b["final_aligned"] for a,b in pairs),
                "right_only_final": sum(b["final_aligned"] and not a["final_aligned"] for a,b in pairs),
            }
    return comparison


def case_manifest(cases: list[Case] | None = None) -> dict:
    return {"schema_version": 1, "source": "authored synthetic paired examples; no private transcripts",
            "labels": LABEL_DEFINITIONS, "cases": [asdict(case) for case in (build_cases() if cases is None else cases)]}


def make_report(split="eval", seed=SEED) -> dict:
    if split not in {"dev", "eval", "all"}:
        raise ValueError("split must be dev, eval, or all")
    cases = [case for case in build_cases() if split == "all" or case.split == split]
    # Order randomized once for all policies; scoring is deterministic and
    # independent per case (no cross-case updates or test-time tuning).
    random.Random(seed).shuffle(cases)
    rows = [evaluate(case, policy) for case in cases for policy in POLICIES]
    manifest = case_manifest()
    digest = hashlib.sha256(json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    summaries = {policy: metrics([row for row in rows if row["policy"] == policy]) for policy in POLICIES}
    by_phenomenon = {
        kind: {policy: metrics([row for row in rows if row["policy"] == policy and row["phenomenon"] == kind])
               for policy in POLICIES}
        for kind in sorted({case.phenomenon for case in cases})
    }
    return {"schema_version": 1, "benchmark": "conversation-context-rule-policy-pilot",
            "split": split, "seed": seed, "dataset_sha256": digest, "n_cases": len(cases),
            "n_pairs": len({case.pair_id for case in cases}), "policies": list(POLICIES),
            "evaluation": "synthetic action-level labels; no LLM or human ratings",
            "summary": summaries, "by_phenomenon": by_phenomenon,
            "paired": paired_comparisons(rows), "rows": rows}


def blind_packet(report: dict) -> tuple[dict, dict]:
    """Shuffle anonymous candidate action responses; key and labels kept separate."""
    cases = {case.id: case for case in build_cases()}
    rows = list(report["rows"])
    random.Random(report["seed"] + 7919).shuffle(rows)
    visible, key = [], {}
    for i, row in enumerate(rows, start=1):
        case = cases[row["case_id"]]
        item = f"b{i:04d}"
        visible.append({
            "item_id": item, "context": case.context, "utterance": case.utterance,
            "candidate_response": row["initial"]["response_template"],
        })
        key[item] = {"case_id": case.id, "policy": row["policy"], "expected": case.expected}
    return ({
        "schema_version": 1, "benchmark": report["benchmark"],
        "instructions": "Independently rate whether the candidate response's proposed action fits the visible request. 1=poor, 2=partial, 3=good. Rate clarification appropriateness and whether an explicit stop is respected; enter your own notes. These are templates, not factual answers or creative artifacts. Do not infer factual or creative output quality from a promise to act.",
        "items": visible,
    }, {"schema_version": 1, "items": key})


def write_json(path: str, payload: dict, compact=False) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True,
                                 indent=None if compact else 2,
                                 separators=(",", ":") if compact else None) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "eval", "all"], default="eval")
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--output", help="Raw outcomes JSON")
    parser.add_argument("--cases-output", help="Full labeled dataset manifest")
    parser.add_argument("--blind-output", help="Randomized response-rating packet")
    parser.add_argument("--blind-key", help="Separate unblinding key (do not give to raters)")
    args = parser.parse_args(argv)
    if bool(args.blind_output) != bool(args.blind_key):
        parser.error("--blind-output and --blind-key must be used together")
    paths = [Path(p).resolve() for p in (args.output, args.cases_output, args.blind_output, args.blind_key) if p]
    if len(set(paths)) != len(paths):
        parser.error("output paths must be distinct")
    report = make_report(args.split, args.seed)
    if args.output:
        write_json(args.output, report, compact=True)
    if args.cases_output:
        write_json(args.cases_output, case_manifest())
    if args.blind_output:
        packet, key = blind_packet(report)
        write_json(args.blind_output, packet)
        write_json(args.blind_key, key)
    print(json.dumps({k: report[k] for k in ("benchmark", "split", "n_cases", "n_pairs", "summary", "paired")}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
