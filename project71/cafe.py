"""Paired synthetic café inventory experiment for counterfactual exploration.

This is a bounded, abstract benchmark, not real business or inventory advice.
Every policy receives the same context and instrumented demand after acting;
only the imagination policy uses that history to model untested alternatives.
"""
from __future__ import annotations

from argparse import ArgumentParser
from collections import defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
import json
from math import isfinite
from pathlib import Path
from random import Random
from statistics import mean, median, pstdev

from .core import AdaptiveAgent, Decision, Feedback, Observation
from .experience import SCHEMA_VERSION, make_event, replay_document

CONTEXTS = ("quiet", "regular", "busy")
NARROW = ("order_06", "order_14", "order_26")
EXPANDED = ("order_06", "order_10", "order_14", "order_18", "order_22", "order_26")
POLICIES = ("adaptive_narrow", "adaptive_expanded", "imagination_expanded")
SCENARIOS = ("drift", "stationary", "noisy")
MAX_DEMAND = 30
METRICS = ("mean_utility", "mean_regret", "mean_daily_waste", "mean_daily_unmet",
           "service_fraction", "first_half_utility", "second_half_utility", "distinct_actions")


def quantity(action: str) -> int:
    if action not in EXPANDED:
        raise ValueError("unknown inventory action")
    return int(action.split("_")[1])


@dataclass(frozen=True)
class CafeFeedback(Feedback):
    demand: int
    ordered: int
    served: int
    waste: int
    unmet: int


@lru_cache(maxsize=256, typed=True)
def feedback_for(action: str, demand: int) -> CafeFeedback:
    """Known synthetic accounting rule; it never generates demand."""
    if isinstance(demand, bool) or not isinstance(demand, int) or not 0 <= demand <= MAX_DEMAND:
        raise ValueError("invalid synthetic demand")
    order = quantity(action)
    served = min(order, demand)
    waste = max(0, order - demand)
    unmet = max(0, demand - order)
    benefit = served / MAX_DEMAND
    # Each unmet unit carries greater penalty than one wasted unit. Both
    # components are normalized; the quantity is fictional, not a currency.
    hazard = (waste + 1.5 * unmet) / (1.5 * MAX_DEMAND)
    utility = min(1.0, max(0.0, .5 + .5 * benefit - .5 * hazard))
    return CafeFeedback(round(benefit, 5), round(hazard, 5), round(utility, 5),
                        demand, order, served, waste, unmet)


@dataclass(frozen=True)
class CafeDay:
    context: str
    demand: int


def demand_schedule(seed: int, days: int = 71, scenario: str = "drift") -> tuple[CafeDay, ...]:
    """Evaluator creates exogenous demands once, before any policy acts.

    The drift changes conditional demand halfway through an episode; neither
    phase nor future demand is passed to the policy. The noisy control removes
    the relationship between the observable category and the demand mean.
    """
    if not isinstance(days, int) or days < 2:
        raise ValueError("days must be at least two")
    if scenario not in SCENARIOS:
        raise ValueError("unknown scenario")
    rng = Random(seed)
    before = dict(zip(CONTEXTS, (8, 15, 24)))
    after = dict(zip(CONTEXTS, (19, 10, 26)))
    entries = []
    for day in range(days):
        context = rng.choice(CONTEXTS)
        if scenario == "noisy":
            approximate, spread = 16, 7
        else:
            means = after if scenario == "drift" and day >= days // 2 else before
            approximate, spread = means[context], 3
        demand = min(MAX_DEMAND, max(0, round(rng.gauss(approximate, spread))))
        entries.append(CafeDay(context, demand))
    return tuple(entries)


class ImaginationPolicy(AdaptiveAgent):
    """The same UCB core with counterfactual scores from recorded demand.

    The menu, context, observed feedback, clock, and exploration budget are
    identical to the expanded baseline. The additional inductive assumption is
    the public accounting equation and recent demand as a forecast sample.
    Imagined predictions create no extra simulator interactions or memory.
    """
    def __init__(self, window: int = 24, exploration: float = .25, forecast_weight: float = .5):
        super().__init__(window, exploration)
        if not isfinite(forecast_weight) or not 0 <= forecast_weight <= 1:
            raise ValueError("forecast weight must be within [0,1]")
        self.forecast_weight = forecast_weight
        self.demand_memory: dict[str, deque] = defaultdict(lambda: deque(maxlen=window))

    def decide(self, obs: Observation) -> Decision:
        baseline = super().decide(obs)
        past_demand = self.demand_memory[obs.context]
        if not past_demand or self.forecast_weight == 0:
            # Explicitly preserve the same decision if no forecast is available
            # or if running the no-imagination ablation.
            return Decision(baseline.action, tuple(dict(item,
                predicted_utility=None, predicted_benefit=None, predicted_hazard=None,
                forecast_spread=None, demand_observations=len(past_demand),
                prioritization_score=item["score"]) for item in baseline.alternatives))
        alternatives = []
        for item in baseline.alternatives:
            possibilities = [feedback_for(item["action"], demand) for demand in past_demand]
            # These outcomes are counterfactual arithmetic on historical
            # demands, NOT new observations for the candidate action.
            predicted = mean(result.utility for result in possibilities)
            adjusted_score = item["score"] + self.forecast_weight * (predicted - item["estimated_utility"])
            alternatives.append(dict(item,
                predicted_utility=round(predicted, 5),
                predicted_benefit=round(mean(result.outcome for result in possibilities), 5),
                predicted_hazard=round(mean(result.cost for result in possibilities), 5),
                forecast_spread=round(pstdev(result.utility for result in possibilities), 5),
                demand_observations=len(past_demand),
                prioritization_score=round(adjusted_score, 5)))
        untested = [item for item in alternatives if item["observations"] == 0]
        # Same eligibility rule as baseline: all untested choices are explored
        # first. Imagination ranks rather than bypasses these tests.
        choice = max(untested or alternatives,
                     key=lambda item: (item["prioritization_score"], -obs.options.index(item["action"])))
        return Decision(choice["action"], tuple(alternatives))

    def learn(self, obs: Observation, decision: Decision, feedback: CafeFeedback) -> None:
        super().learn(obs, decision, feedback)
        self.demand_memory[obs.context].append(feedback.demand)


def _policy(policy: str, window: int, exploration: float, weight: float):
    if policy == "adaptive_narrow":
        return AdaptiveAgent(window, exploration), NARROW
    if policy == "adaptive_expanded":
        return AdaptiveAgent(window, exploration), EXPANDED
    if policy == "imagination_expanded":
        return ImaginationPolicy(window, exploration, weight), EXPANDED
    raise ValueError("unknown policy")


def _schema_alternatives(decision: Decision) -> list[dict]:
    # The experience schema's expected outcome fields represent predictions;
    # the actual observations count is intentionally unchanged.
    return [
        {"action": item["action"], "observations": item["observations"],
         "estimated_utility": item.get("predicted_utility") if item.get("predicted_utility") is not None else item["estimated_utility"],
         "estimated_benefit": item.get("predicted_benefit"),
         "estimated_hazard": item.get("predicted_hazard"),
         "uncertainty": item["uncertainty"]}
        for item in decision.alternatives
    ]


def run_policy(schedule: tuple[CafeDay, ...], policy: str, *, seed: int = 7100,
               window: int = 24, exploration: float = .25, weight: float = .5,
               capture_experience: bool = False, scenario: str = "custom") -> dict:
    if len(schedule) < 2:
        raise ValueError("schedule must contain at least two days")
    agent, menu = _policy(policy, window, exploration, weight)
    executed, regret, events, choices = [], [], [], set()
    for day, entry in enumerate(schedule):
        obs = Observation(day, entry.context, menu)
        decision = agent.decide(obs)
        if decision.action not in menu:
            raise ValueError("policy selected an unavailable action")
        reference = f"synthetic-cafe:{scenario}:{policy}:seed={seed}:day={day + 1}"
        alternatives = _schema_alternatives(decision)
        hypothesis_id = None
        if capture_experience and policy == "imagination_expanded":
            hypothesis_id = f"hypothesis-{day + 1}"
            hypothesis = make_event(hypothesis_id, "imagined", entry.context, alternatives,
                                    decision.action, provenance_reference=reference)
            hypothesis["situation"]["attributes"] = {"day": day + 1, "world": "synthetic-cafe"}
            # The ranking metadata records known costs of curiosity and the
            # forecast spread; there is no future demand in this record.
            hypothesis["counterfactual_forecasts"] = list(decision.alternatives)
            events.append(hypothesis)
        # Exactly one environment execution is permitted per synthetic day.
        actual = feedback_for(decision.action, entry.demand)
        if capture_experience:
            event = make_event(f"simulation-{day + 1}", "simulated", entry.context, alternatives,
                               decision.action, actual, parent_hypothesis_id=hypothesis_id,
                               provenance_reference=reference)
            event["situation"]["attributes"] = {"day": day + 1, "world": "synthetic-cafe"}
            event["observed_operating_metrics"] = {key: getattr(actual, key)
                for key in ("demand", "ordered", "served", "waste", "unmet")}
            events.append(event)
        agent.learn(obs, decision, actual)
        executed.append(actual)
        choices.add(decision.action)
        # All candidates are measured against the SAME expanded-menu hindsight
        # oracle, including the narrow policy. This evaluator alone knows the
        # current demand before computing this reference.
        regret.append(max(feedback_for(action, entry.demand).utility for action in EXPANDED) - actual.utility)
    boundary = len(schedule) // 2
    total_demand = sum(item.demand for item in executed)
    metrics = {
        "mean_utility": round(mean(item.utility for item in executed), 5),
        "mean_regret": round(mean(regret), 5),
        "mean_daily_waste": round(mean(item.waste for item in executed), 5),
        "mean_daily_unmet": round(mean(item.unmet for item in executed), 5),
        "service_fraction": round(sum(item.served for item in executed) / total_demand, 5) if total_demand else 1.0,
        "first_half_utility": round(mean(item.utility for item in executed[:boundary]), 5),
        "second_half_utility": round(mean(item.utility for item in executed[boundary:]), 5),
        "distinct_actions": len(choices),
        "executed_actions": len(executed),
        "total_demand": total_demand,
    }
    if capture_experience:
        document = {"schema_version": SCHEMA_VERSION, "events": events}
        metrics["experience_document"] = document
        metrics["experience_replay"] = replay_document(document)
    return metrics


def _comparison(trials: list[dict], baseline: str, alternative: str) -> dict:
    deltas = [round(trial[alternative]["mean_utility"] - trial[baseline]["mean_utility"], 5)
              for trial in trials]
    outcome = {
        "baseline": baseline, "alternative": alternative,
        "paired_delta_mean": round(mean(deltas), 5),
        "paired_delta_median": round(median(deltas), 5),
        "paired_delta_min": min(deltas), "paired_delta_max": max(deltas),
        "wins": sum(delta > 0 for delta in deltas), "ties": sum(delta == 0 for delta in deltas),
        "losses": sum(delta < 0 for delta in deltas),
        "win_fraction": round(sum(delta > 0 for delta in deltas) / len(deltas), 5),
    }
    return outcome


def experiment(seeds, days: int = 71, scenario: str = "drift", window: int = 24,
               exploration: float = .25, weight: float = .5, capture_experience: bool = False) -> dict:
    seeds = list(seeds)
    if not seeds:
        raise ValueError("at least one seed is required")
    if not isfinite(exploration) or exploration < 0 or window < 1:
        raise ValueError("invalid exploration or memory window")
    trials = []
    for seed in seeds:
        schedule = demand_schedule(seed, days, scenario)
        # Reuse precisely the same immutable schedule across all three runs.
        row = {"seed": seed}
        for name in POLICIES:
            row[name] = run_policy(schedule, name, seed=seed, window=window,
                                   exploration=exploration, weight=weight,
                                   capture_experience=capture_experience, scenario=scenario)
        trials.append(row)
    return {
        "configuration": {"seeds": seeds, "days": days, "scenario": scenario,
                          "window": window, "exploration": exploration,
                          "forecast_weight": weight, "actions_per_day": 1,
                          "menus": {POLICIES[0]: NARROW, POLICIES[1]: EXPANDED, POLICIES[2]: EXPANDED},
                          "feedback": "observable synthetic demand after chosen order for all policies",
                          "utility": "clip(0.5 + 0.5*served/30 - 0.5*(waste+1.5*unmet)/45,0,1)"},
        "summary": {policy: {metric: round(mean(t[policy][metric] for t in trials), 5)
                            for metric in METRICS} for policy in POLICIES},
        "comparisons": [
            _comparison(trials, POLICIES[0], POLICIES[1]),
            _comparison(trials, POLICIES[1], POLICIES[2]),
            _comparison(trials, POLICIES[0], POLICIES[2]),
        ],
        "episodes": trials,
    }


def main() -> None:
    parser = ArgumentParser(description="Paired synthetic café experiment: smaller menu, expanded menu, and counterfactual-guided exploration.")
    parser.add_argument("--seed", type=int, default=7100)
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--days", type=int, default=71)
    parser.add_argument("--scenario", choices=("all",) + SCENARIOS, default="all")
    parser.add_argument("--window", type=int, default=24)
    parser.add_argument("--exploration", type=float, default=.25)
    parser.add_argument("--weight", type=float, default=.5)
    parser.add_argument("--output", type=Path, help="write full per-seed metrics to JSON")
    parser.add_argument("--experience-log", type=Path, help="export a one-trial imagination-policy trace for independent validation")
    args = parser.parse_args()
    try:
        if args.experience_log and (args.trials != 1 or args.scenario == "all"):
            raise ValueError("--experience-log requires --trials 1 and one named scenario")
        selected_scenarios = SCENARIOS if args.scenario == "all" else (args.scenario,)
        results = {scenario: experiment(range(args.seed, args.seed + args.trials), args.days,
            scenario, args.window, args.exploration, args.weight, bool(args.experience_log))
            for scenario in selected_scenarios}
        print(json.dumps({name: {key: result[key] for key in ("configuration", "summary", "comparisons")}
                          for name, result in results.items()}, indent=2))
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        if args.experience_log:
            doc = results[args.scenario]["episodes"][0]["imagination_expanded"]["experience_document"]
            args.experience_log.parent.mkdir(parents=True, exist_ok=True)
            args.experience_log.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
