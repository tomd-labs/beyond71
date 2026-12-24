"""The Last 71 Seconds: a fictional, symbolic resource-and-feedback benchmark."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from itertools import combinations
import json
import math
from pathlib import Path
import random
from statistics import mean

BUDGET = 71
ENERGY = 10
GOAL = 15
SCENARIOS = ("stationary", "drift", "noisy")
POLICIES = ("fixed", "feedback", "imagination", "imagination_horizon")


@dataclass(frozen=True)
class Token:
    name: str
    signal: int  # public, fallible clue; not an actual physical property
    cost: int


@dataclass(frozen=True)
class Action:
    members: tuple[int, ...]
    time: int
    energy: int


@dataclass(frozen=True)
class World:
    tokens: tuple[Token, ...]
    early: tuple[int, ...]
    late: tuple[int, ...]
    interactions: tuple[tuple[int, ...], ...]
    scenario: str


@dataclass(frozen=True)
class Evidence:
    members: tuple[int, ...]
    phase: int
    feedback: int


def world_for(seed: int, scenario: str) -> World:
    if scenario not in SCENARIOS:
        raise ValueError("unknown scenario")
    rng = random.Random(seed)
    true = [rng.randint(-3, 4) for _ in range(7)]
    signals = [
        rng.randint(-3, 4) if scenario == "noisy" else max(-3, min(4, v + rng.randint(-2, 2)))
        for v in true
    ]
    tokens = tuple(Token(f"T{i + 1}", signals[i], rng.randint(0, 2)) for i in range(7))
    late = tuple(-v + rng.randint(-1, 1) for v in true) if scenario == "drift" else tuple(true)
    interactions = tuple(tuple(rng.randint(-2, 2) for _ in true) for _ in true)
    return World(tokens, tuple(true), late, interactions, scenario)


def candidates(tokens: tuple[Token, ...], elapsed: int, energy: int,
               used: set[tuple[int, ...]]) -> list[Action]:
    """Generate all one- and two-token compositions from available symbols."""
    # A visible availability change, shared by every policy at the same tick.
    available = tuple(i for i in range(len(tokens)) if elapsed < 35 or i not in (0, 1))
    actions = []
    for size in (1, 2):
        for members in combinations(available, size):
            time = 7 + 3 * (size - 1) + max(tokens[i].cost for i in members)
            if members not in used and time <= BUDGET - elapsed and size <= energy:
                actions.append(Action(members, time, size))
    return actions


def outcome(world: World, action: Action, phase: int) -> int:
    effects = world.early if phase == 0 else world.late
    result = sum(effects[i] for i in action.members)
    if len(action.members) == 2:
        a, b = action.members
        result += world.interactions[a][b]
    return result


def estimate(action: Action, tokens: tuple[Token, ...], records: list[Evidence],
             phase: int, weight: float) -> tuple[float, float, float]:
    """Rank a hypothesis using public signals and observed feedback only."""
    empirical = []
    uncertainty = 0.0
    for member in action.members:
        matches = [e for e in records if member in e.members and e.phase == phase]
        # Attribution is deliberately approximate; interactions are not known.
        prior = weight * tokens[member].signal
        estimate = (prior + sum(e.feedback / len(e.members) for e in matches)) / (1 + len(matches))
        empirical.append(estimate)
        uncertainty += 1 / math.sqrt(1 + len(matches))
    predicted = sum(empirical)
    score = (predicted + 0.65 * uncertainty) / action.time
    return predicted, uncertainty, score


def choose(policy: str, tokens: tuple[Token, ...], actions: list[Action],
           evidence: list[Evidence], phase: int, weight: float = 1.0,
           elapsed: int = 0, energy: int = ENERGY, charge: int = 0,
           used: set[tuple[int, ...]] | None = None) -> Action:
    if policy == "fixed":
        return min(actions, key=lambda a: (a.time, a.members))
    if policy not in POLICIES:
        raise ValueError("unknown policy")
    if policy == "imagination_horizon":
        def horizon(a: Action) -> float:
            predicted, uncertainty, immediate = estimate(a, tokens, evidence, phase, weight)
            next_elapsed = elapsed + a.time
            next_phase = int(next_elapsed >= 35)
            if charge + predicted >= GOAL:
                return immediate
            # Known access/time dynamics only; no simulated feedback or hidden effects.
            next_used = set() if next_phase != phase else (used or set()) | {a.members}
            future = candidates(tokens, next_elapsed, energy - a.energy, next_used)
            if not future:
                return immediate
            scores = []
            for b in future:
                p, u, _ = estimate(b, tokens, evidence, next_phase, weight)
                scores.append((predicted + p + 0.65 * (uncertainty + u)) / (a.time + b.time))
            return max(scores)
        return max(actions, key=lambda a: (horizon(a), -a.time, tuple(-i for i in a.members)))
    prior_weight = weight if policy == "imagination" else 0.0
    return max(actions, key=lambda a: (estimate(a, tokens, evidence, phase, prior_weight)[2],
                                       -a.time, tuple(-i for i in a.members)))


def run(world: World, policy: str, weight: float = 1.0, trace: bool = False) -> dict:
    elapsed, energy, charge, failures, attempts = 0, ENERGY, 0, 0, 0
    evidence: list[Evidence] = []
    used: set[tuple[int, ...]] = set()
    history = []
    phase = 0
    while charge < GOAL:
        next_phase = int(elapsed >= 35)
        if next_phase != phase:
            phase = next_phase
            used.clear()
        actions = candidates(world.tokens, elapsed, energy, used)
        if not actions:
            break
        action = choose(policy, world.tokens, actions, evidence, phase, weight, elapsed, energy, charge, used)
        if trace:
            alternatives = []
            if policy in ("imagination", "imagination_horizon"):
                for a in actions:
                    p, u, s = estimate(a, world.tokens, evidence, phase, weight)
                    alternatives.append({"members": a.members, "predicted": p, "uncertainty_heuristic": u,
                                         "immediate_ranking": s, "provenance": "imagined"})
        feedback = outcome(world, action, phase)
        elapsed += action.time
        energy -= action.energy
        attempts += 1
        failures += int(feedback <= 0)
        charge = max(0, charge + feedback)
        evidence.append(Evidence(action.members, phase, feedback))
        used.add(action.members)
        if trace:
            history.append({"elapsed": elapsed, "energy": energy, "charge": charge,
                            "hypotheses": alternatives,
                            "executed": {**asdict(action), "phase": phase, "feedback": feedback,
                                         "provenance": "simulated"}})
    result = {"solved": charge >= GOAL, "elapsed": elapsed, "energy_used": ENERGY - energy,
              "attempts": attempts, "failed_attempts": failures, "charge": charge}
    if trace:
        result["trace"] = history
    return result


def benchmark(seed: int, trials: int, scenario: str, weight: float = 1.0,
              trace: bool = False) -> dict:
    if trials < 1 or not math.isfinite(weight) or weight < 0:
        raise ValueError("trials must be positive and weight finite/nonnegative")
    episodes = []
    for s in range(seed, seed + trials):
        w = world_for(s, scenario)
        episodes.append({"seed": s, "public_tokens": [asdict(t) for t in w.tokens],
                         **{p: run(w, p, weight, trace) for p in POLICIES}})
    summary = {}
    for policy in POLICIES:
        runs = [e[policy] for e in episodes]
        solved = [r for r in runs if r["solved"]]
        summary[policy] = {
            "solution_fraction": len(solved) / trials,
            "mean_solved_time": mean(r["elapsed"] for r in solved) if solved else None,
            # Penalize failed episodes with the full horizon for paired comparison.
            "mean_penalized_time": mean(r["elapsed"] if r["solved"] else BUDGET for r in runs),
            "mean_failed_attempts": mean(r["failed_attempts"] for r in runs),
            "mean_attempts": mean(r["attempts"] for r in runs),
            "mean_energy_used": mean(r["energy_used"] for r in runs),
        }
    paired = {}
    for baseline in ("fixed", "feedback"):
        diffs = [int(e["imagination"]["solved"]) - int(e[baseline]["solved"]) for e in episodes]
        paired[baseline] = {"imagination_only": diffs.count(1), "baseline_only": diffs.count(-1),
                            "same_solution_status": diffs.count(0), "solution_fraction_delta": mean(diffs)}
    diffs = [int(e["imagination_horizon"]["solved"]) - int(e["imagination"]["solved"]) for e in episodes]
    paired["horizon_vs_immediate"] = {"horizon_only": diffs.count(1), "immediate_only": diffs.count(-1),
                                       "same_solution_status": diffs.count(0), "solution_fraction_delta": mean(diffs)}
    return {"configuration": {"seed": seed, "trials": trials, "scenario": scenario,
                              "weight": weight, "time_budget": BUDGET, "energy_budget": ENERGY,
                              "goal_charge": GOAL},
            "summary": summary, "paired": paired, "episodes": episodes}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=81000)
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--scenario", choices=(*SCENARIOS, "all"), default="all")
    parser.add_argument("--weight", type=float, default=1.0)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    scenarios = SCENARIOS if args.scenario == "all" else (args.scenario,)
    data = {s: benchmark(args.seed, args.trials, s, args.weight, args.trace) for s in scenarios}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({s: {"summary": r["summary"], "paired": r["paired"]} for s, r in data.items()}, indent=2))


if __name__ == "__main__":
    main()
