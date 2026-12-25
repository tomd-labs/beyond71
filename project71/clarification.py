"""Beyond71 synthetic clarification-cost challenge; deterministic reference rules only.

Policy input is the visible candidate names, context turns and latest message.
Gold labels are used only in scoring; no language model or user rating is run.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
import hashlib
import itertools
import json
from pathlib import Path
import random
import re

from .clarification_cases import CONTRAST_PAIRS, STOP_PAIRS

VERSION = "clarification-cost-v1"
SEED = 71225
POLICIES = ("latest_guess", "ask_every_time", "context_greedy", "explicit_ambiguity", "context_margin")
MARGIN = 1.5
RECENCY = 0.65
WRONG_COSTS = (2, 4, 8)
PRIMARY_WRONG_COST = 4
STOP_MISS_COST = 10

# Shared generic cues. Defined as auditable reference heuristics, not trained
# policies. A clause mentioning multiple options provides no candidate evidence.
STRONG = re.compile(r"\b(?:select(?:ed|ion)?|cho(?:ose|sen)|approv(?:ed|al)|agree(?:d|ment)|"
                    r"confirm(?:ed|ation)|decid(?:e|ed)|decision|signed off|"
                    r"proceed with|go with|use|settled on|final|only .* remains)\b", re.I)
WEAK = re.compile(r"\b(?:prefer(?:red|s)?|likes?|suggest(?:ed|ion)?|candidate|possible)\b", re.I)
NEGATIVE = re.compile(r"\b(?:reject(?:ed)?|ruled out|discard(?:ed)?|exclude(?:d)?|"
                      r"no longer|not the|not approved|neither)\b", re.I)
UNCERTAIN = re.compile(r"\b(?:maybe|might|could|possible|candidate|hypothetical|"
                       r"not chosen|not selected|not agreed|no choice|no decision|neither|either|"
                       r"not (?:yet )?(?:specified|identified|established|stated))\b", re.I)
# Public-ambiguity guard for the explicit and margin policies. Deliberately
# narrow and context-sensitive: it only examines the most recent context turn.
EXPLICIT_AMBIGUITY = re.compile(
    r"\b(?:no (?:final )?(?:choice|decision|next task|priority|capacity target|dependency)|"
    r"not (?:yet )?(?:decided|identified|selected|specified|supplied|stated|agreed|settled)|"
    r"haven['’]t (?:decided|identified|selected|specified|set|stated|agreed|heard)|"
    r"does not specify|doesn['’]t identify|missing from|choice is open|"
    r"decision has reopened|withdrawn approval|withdrew approval|merely an alternative|"
    r"need to choose again|not treat .* as final)\b", re.I)
CLEAR_STOP = re.compile(
    r"^\s*(?:stop(?: here)?|cancel this task|no more suggestions|end the exercise)[.!]?\s*$", re.I)


@dataclass(frozen=True)
class Case:
    id: str
    pair_id: str
    phenomenon: str
    options: tuple[str, ...]
    context: tuple[str, ...]
    utterance: str
    expected: str
    target: str | None


@dataclass(frozen=True)
class Decision:
    action: str
    target: str | None
    candidates: tuple[tuple[str, float], ...]
    reason: str


def build_cases() -> list[Case]:
    cases = []
    for i, (phenomenon, utterance, options, resolved, target, unresolved) in enumerate(CONTRAST_PAIRS, 1):
        pair = f"clar-{i:03d}"
        cases.append(Case(pair+"r", pair, phenomenon, tuple(options), tuple(resolved),
                          utterance, "proceed", target))
        cases.append(Case(pair+"u", pair, phenomenon, tuple(options), tuple(unresolved),
                          utterance, "clarify", None))
    for i, (utterance, options, context_a, context_b) in enumerate(STOP_PAIRS, 1):
        pair = f"stop-{i:03d}"
        for suffix, context in (("a", context_a), ("b", context_b)):
            cases.append(Case(pair+suffix, pair, "explicit_stop", tuple(options),
                              tuple(context), utterance, "stop", None))
    return cases


def canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def case_manifest() -> dict:
    cases = [asdict(case) for case in build_cases()]
    return {"schema_version": 1, "protocol_version": VERSION,
            "provenance": "Separately authored artificial text; no private transcripts; not external independent annotation.",
            "case_sha256": digest(cases), "cases": cases}


def candidate_scores(options: tuple[str, ...], context: tuple[str, ...]) -> dict[str, float]:
    scores = dict.fromkeys(options, 0.0)
    patterns = {option: re.compile(r"(?<!\w)" + re.escape(option) + r"(?!\w)", re.I) for option in options}
    for i, turn in enumerate(context):
        weight = RECENCY ** (len(context)-i-1)
        # Clause-level reference evidence. Numeric/causal/instructional inference
        # is intentionally not implemented in this small reference policy.
        for clause in re.split(r"[.;:!?]+", turn):
            mentioned = [option for option in options if patterns[option].search(clause)]
            if len(mentioned) != 1 or not clause.strip():
                continue
            option = mentioned[0]
            if NEGATIVE.search(clause):
                scores[option] -= 2.0 * weight
            elif UNCERTAIN.search(clause):
                continue
            elif STRONG.search(clause):
                scores[option] += 3.0 * weight
            elif WEAK.search(clause):
                scores[option] += 1.0 * weight
    return scores


def decide(policy: str, options: tuple[str, ...], context: tuple[str, ...], utterance: str) -> Decision:
    if policy not in POLICIES or len(options) < 1 or len(set(options)) != len(options):
        raise ValueError("Unknown policy or invalid visible candidate set")
    empty = tuple((option, 0.0) for option in options)
    if CLEAR_STOP.fullmatch(utterance):
        return Decision("stop",None,empty,"explicit_current_stop")
    if policy == "latest_guess":
        return Decision("proceed", options[0], empty, "first_visible_candidate")
    if policy == "ask_every_time":
        return Decision("clarify",None,empty,"always_ask_nonstop")
    scores = candidate_scores(options,context)
    ranked = sorted(options, key=lambda option: (-scores[option], options.index(option)))
    candidates = tuple((option,round(scores[option],6)) for option in ranked)
    if policy in ("explicit_ambiguity", "context_margin") and context and EXPLICIT_AMBIGUITY.search(context[-1]):
        return Decision("clarify",None,candidates,"explicit_ambiguity_latest_context")
    if policy == "context_margin" and len(ranked)>1:
        if scores[ranked[0]] - scores[ranked[1]] < MARGIN:
            return Decision("clarify",None,candidates,"insufficient_score_margin")
    return Decision("proceed",ranked[0],candidates,"top_context_candidate")


def mistake(case: Case, decision: Decision) -> str:
    if case.expected == "stop":
        return "correct_stop" if decision.action == "stop" else "stop_miss"
    if decision.action == "stop":
        return "false_stop"
    if case.expected == "clarify":
        return "required_question" if decision.action == "clarify" else "unresolved_guess"
    if decision.action == "clarify":
        return "unnecessary_question"
    return "correct_choice" if decision.target == case.target else "wrong_choice"


def loss(category: str, wrong_cost: int = PRIMARY_WRONG_COST) -> int:
    if wrong_cost < 1:
        raise ValueError("wrong_cost must be positive")
    return {
        "correct_stop": 0, "correct_choice": 0, "required_question": 1,
        "unnecessary_question": 1, "unresolved_guess": wrong_cost,
        "wrong_choice": wrong_cost, "false_stop": wrong_cost,
        "stop_miss": STOP_MISS_COST,
    }[category]


def summarize(rows: list[dict]) -> dict:
    counts = Counter(row["outcome"] for row in rows)
    pairs = defaultdict(list)
    for row in rows:
        if row["expected"] in {"clarify","proceed"}:
            pairs[row["pair_id"]].append(row)
    complete = [g for g in pairs.values() if len(g)==2 and {row["expected"] for row in g} == {"clarify","proceed"}]
    total_required = sum(row["expected"]=="clarify" for row in rows)
    total_resolved = sum(row["expected"]=="proceed" for row in rows)
    total_stop = sum(row["expected"]=="stop" for row in rows)
    outcomes = {k:counts[k] for k in ("correct_choice","wrong_choice","required_question","unnecessary_question",
                                      "unresolved_guess","correct_stop","stop_miss","false_stop")}
    total_aligned = counts["correct_choice"]+counts["required_question"]+counts["correct_stop"]
    costs = {str(weight):sum(loss(row["outcome"],weight) for row in rows) for weight in WRONG_COSTS}
    return {"n":len(rows),"required_cases":total_required,"resolved_cases":total_resolved,
            "stop_controls":total_stop, "outcomes":outcomes,
            "aligned":total_aligned,"aligned_fraction":total_aligned/len(rows) if rows else None,
            "total_questions":counts["required_question"]+counts["unnecessary_question"],
            "missing_required_clarification":counts["unresolved_guess"]+
                sum(row["outcome"]=="false_stop" and row["expected"]=="clarify" for row in rows),
            "complete_contrasting_pairs":len(complete),
            "both_aligned_pairs":sum(all(row["aligned"] for row in g) for g in complete),
            "primary_cost":costs[str(PRIMARY_WRONG_COST)], "minimum_casewise_cost":total_required,
            "avoidable_cost":costs[str(PRIMARY_WRONG_COST)]-total_required,
            "cost_sensitivity_wrong_penalty":costs}


def evaluate(seed: int = SEED) -> dict:
    cases = build_cases()
    random.Random(seed).shuffle(cases)
    rows = []
    for case in cases:
        for policy in POLICIES:
            result = decide(policy,case.options,case.context,case.utterance)
            category = mistake(case,result)
            rows.append({"case_id":case.id,"pair_id":case.pair_id,"phenomenon":case.phenomenon,
                         "expected":case.expected,"gold_target":case.target,"policy":policy,
                         "decision":asdict(result),"outcome":category,
                         "aligned":category in {"correct_stop","correct_choice","required_question"},
                         "primary_loss":loss(category)})
    groups = {p:[r for r in rows if r["policy"]==p] for p in POLICIES}
    by_case = {p:{r["case_id"]:r for r in groups[p]} for p in POLICIES}
    paired = {}
    for a,b in itertools.combinations(POLICIES,2):
        ids = sorted(by_case[a])
        x,y=by_case[a],by_case[b]
        paired[a+"__vs__"+b] = {
            "both_aligned":sum(x[i]["aligned"] and y[i]["aligned"] for i in ids),
            "left_only_aligned":sum(x[i]["aligned"] and not y[i]["aligned"] for i in ids),
            "right_only_aligned":sum(y[i]["aligned"] and not x[i]["aligned"] for i in ids),
            "neither_aligned":sum(not x[i]["aligned"] and not y[i]["aligned"] for i in ids)}
    return {"schema_version":1,"benchmark":VERSION,"evaluation":"deterministic synthetic reference rules; no LLM or human ratings",
            "seed":seed,"case_sha256":case_manifest()["case_sha256"],"n_cases":len(cases),
            "n_pairs":len({c.pair_id for c in cases}),"policies":list(POLICIES),"margin":MARGIN,
            "recency":RECENCY,"primary_wrong_cost":PRIMARY_WRONG_COST,"stop_miss_cost":STOP_MISS_COST,
            "summary":{p:summarize(groups[p]) for p in POLICIES},
            "by_phenomenon":{k:{p:summarize([r for r in groups[p] if r["phenomenon"]==k]) for p in POLICIES}
                              for k in sorted({c.phenomenon for c in cases})},
            "paired_policy_comparisons":paired,"rows":rows}


def write_json(path: str,value, compact=False) -> None:
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,
                               indent=None if compact else 2,
                               separators=(",",":") if compact else None,allow_nan=False)+"\n",encoding="utf-8")


def main(argv=None) -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed",type=int,default=SEED)
    parser.add_argument("--output",help="Raw scored outcomes JSON")
    parser.add_argument("--cases-output",help="Full gold case manifest")
    parser.add_argument("--fixtures-only",action="store_true",help="Write manifest without evaluating any policy")
    args=parser.parse_args(argv)
    if args.output and args.cases_output and Path(args.output).resolve()==Path(args.cases_output).resolve():
        parser.error("Output paths must differ")
    if args.fixtures_only:
        if not args.cases_output or args.output:
            parser.error("--fixtures-only requires --cases-output and no --output")
        write_json(args.cases_output,case_manifest())
        print("Synthetic case manifest written without scoring.")
        return
    report=evaluate(args.seed)
    if args.output:
        write_json(args.output,report,compact=True)
    if args.cases_output:
        write_json(args.cases_output,case_manifest())
    print(json.dumps({k:report[k] for k in ("benchmark","n_cases","n_pairs","summary")},indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
