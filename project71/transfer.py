"""Cross-family compositional improvisation in abstract synthetic worlds."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from itertools import combinations
import json
import math
from pathlib import Path
import random
from statistics import mean

TIME, ENERGY, GOAL = 55, 10, 12
POLICIES = ("planning", "feedback", "prior", "calibrated", "lookahead", "no_probe")
# All families and seeds are declared before the reported evaluation.
FAMILIES = {
    "familiar": ("ABC", "sum", "informative", False),
    "roles": ("DE", "sum", "informative", False),
    "transition": ("ABC", "bottleneck", "informative", False),
    "both": ("DE", "contrast", "informative", False),
    "misleading": ("DE", "bottleneck", "misleading", False),
    "noisy": ("DE", "contrast", "noisy", False),
    "hidden_change": ("DE", "contrast", "informative", True),
}
DEV_ROLES = frozenset(tuple(sorted(p)) for p in combinations("AABBCC", 2))


@dataclass(frozen=True)
class Object:
    role: str
    signal: float
    cost: int


@dataclass(frozen=True)
class Action:
    kind: str
    items: tuple[int, ...]
    time: int
    energy: int


@dataclass(frozen=True)
class World:
    objects: tuple[Object, ...]
    effects: tuple[float, ...]
    late: tuple[float, ...]
    rule: str
    change: bool


def world_for(seed: int, family: str) -> World:
    roles, rule, clue, change = FAMILIES[family]
    rng = random.Random(seed)
    effects = tuple(rng.randint(-3, 5) for _ in range(6))
    late = tuple(-x + rng.randint(-1, 1) for x in effects)
    objects = []
    for i, value in enumerate(effects):
        signal = rng.randint(-3, 5) if clue == "noisy" else (
            (-value if clue == "misleading" else value) + rng.randint(-2, 2))
        objects.append(Object(roles[i % len(roles)], signal, rng.randint(0, 2)))
    return World(tuple(objects), effects, late, rule, change)


def feasible(objects, elapsed, energy, used, allow_probe=True):
    available = [i for i in range(len(objects)) if elapsed < 30 or i not in (0,)]
    out = []
    for size in (1, 2):
        for items in combinations(available, size):
            t = 6 + 3 * (size - 1) + max(objects[i].cost for i in items)
            a = Action("use", items, t, size)
            if t <= TIME - elapsed and size <= energy and ("use", items) not in used:
                out.append(a)
    if allow_probe:
        for i in available:
            a = Action("probe", (i,), 4, 1)
            if elapsed + a.time <= TIME and energy >= 1 and ("probe", (i,)) not in used:
                out.append(a)
    return out


def execute(world: World, action: Action, elapsed: int) -> float:
    effects = world.late if world.change and elapsed >= 27 else world.effects
    values = [effects[i] for i in action.items]
    if action.kind == "probe" or len(values) == 1:
        return values[0]
    # Hidden role-combination effect: held-out roles alter actual dynamics, not just names.
    pair = tuple(sorted(world.objects[i].role for i in action.items))
    role_effect = {("A", "B"): 1, ("B", "C"): -1, ("D", "D"): -2,
                   ("D", "E"): 3, ("E", "E"): -1}.get(pair, 0)
    if world.rule == "sum":
        return sum(values) + role_effect
    if world.rule == "bottleneck":
        return 2 * min(values) + 1 + role_effect
    if world.rule == "contrast":
        return abs(values[0] - values[1]) - 2 + role_effect
    raise ValueError("invalid hidden rule")


def predicted(action, objects, records, weight):
    estimates, uncertainty = [], 0.0
    for i in action.items:
        observations = [y / len(a.items) if a.kind == "use" else y
                        for a, y in records[-8:] if i in a.items]
        estimates.append((weight * objects[i].signal + sum(observations)) / (1 + len(observations)))
        uncertainty += 1 / math.sqrt(1 + len(observations))
    return sum(estimates), uncertainty


def rank(action, objects, records, weight, elapsed):
    p, u = predicted(action, objects, records, weight)
    if action.kind == "probe":
        # Information has a limited value when few moves remain.
        return 0.30 * u * max(0, (TIME - elapsed - 10) / 45)
    return (p + 0.7 * u) / action.time


def choose(policy, objects, actions, records, weight, elapsed, energy, charge, used):
    if policy == "planning":
        # Competitive static one-step public-clue planner: no feedback model.
        return max((a for a in actions if a.kind == "use"), default=None,
                   key=lambda a: (rank(a, objects, [], 1, elapsed), -a.time, a.items))
    def score(a):
        immediate = rank(a, objects, records, weight, elapsed)
        if policy != "lookahead" or a.kind == "probe":
            return immediate
        p, u = predicted(a, objects, records, weight)
        if charge + p >= GOAL:
            return immediate
        future = feasible(objects, elapsed + a.time, energy - a.energy,
                          used | {(a.kind, a.items)}, allow_probe=False)
        if not future:
            return immediate
        return max((p + predicted(b, objects, records, weight)[0]
                    + 0.7 * (u + predicted(b, objects, records, weight)[1])) / (a.time + b.time)
                   for b in future)
    return max(actions, default=None, key=lambda a: (score(a), -a.time, a.items))


def run(world, policy, trace=False):
    elapsed = charge = attempts = failures = probes = novel = novel_positive = 0
    energy, recovery, fail_streak = ENERGY, 0, False
    records, used, history, calibration = [], set(), [], []
    # Separate prior forecast and zero-prior prediction errors.
    error_prior = error_neutral = 1.0
    evidence = 0
    for _ in range(ENERGY):
        if charge >= GOAL:
            break
        actions = feasible(world.objects, elapsed, energy, used, allow_probe=policy not in ("planning", "no_probe"))
        if not actions:
            break
        if policy == "feedback":
            weight = 0.0
        elif policy in ("prior", "planning"):
            weight = 1.0
        else:
            # A bounded adaptive reliability heuristic, not a calibrated posterior.
            weight = max(0.0, min(1.0, 2 * error_neutral / (error_neutral + error_prior) - 0.25))
        a = choose(policy, world.objects, actions, records, weight, elapsed, energy, charge, used)
        if a is None:
            break
        estimate, _ = predicted(a, world.objects, records if policy != "planning" else [], weight)
        p1, _ = predicted(a, world.objects, records, 1.0)
        p0, _ = predicted(a, world.objects, records, 0.0)
        y = execute(world, a, elapsed)
        elapsed += a.time
        energy -= a.energy
        used.add((a.kind, a.items))
        records.append((a, y))
        evidence += 1
        error_prior = .75 * error_prior + .25 * abs(p1 - y)
        error_neutral = .75 * error_neutral + .25 * abs(p0 - y)
        if a.kind == "probe":
            probes += 1
        else:
            attempts += 1
            failures += int(y <= 0)
            if y > 0 and fail_streak:
                recovery += 1
            fail_streak = y <= 0
            pair = tuple(sorted(world.objects[i].role for i in a.items))
            is_novel = len(pair) == 2 and pair not in DEV_ROLES
            novel += int(is_novel)
            novel_positive += int(is_novel and y > 0)
            charge = max(0, charge + y)
            probability = 1 / (1 + math.exp(-max(-20, min(20, estimate / 2))))
            calibration.append((probability - int(y > 0)) ** 2)
        if trace:
            history.append({"kind": a.kind, "items": a.items, "time": elapsed, "energy": energy,
                            "predicted": estimate, "prediction_provenance": "imagined",
                            "feedback": y, "feedback_provenance": "simulated",
                            "prior_weight": weight, "charge": charge})
    result = {"solved": charge >= GOAL, "time": elapsed, "energy": ENERGY - energy,
              "charge": charge, "attempts": attempts, "failed_attempts": failures, "probes": probes,
              "novel_pairs": novel, "positive_novel_pairs": novel_positive,
              "recoveries": recovery, "evidence_per_tick": evidence / max(1, elapsed),
              "brier": mean(calibration) if calibration else None}
    if trace:
        result["trace"] = history
    return result


def paired_interval(values):
    """Deterministic percentile paired bootstrap, descriptive 95% interval."""
    rng = random.Random(1771)
    samples = sorted(mean(rng.choices(values, k=len(values))) for _ in range(1000))
    return [samples[25], samples[974]]


def benchmark(seed, trials, family, trace=False):
    if trials < 1:
        raise ValueError("trials must be positive")
    rows = []
    for i in range(seed, seed + trials):
        w = world_for(i, family)
        rows.append({"seed": i, **{p: run(w, p, trace) for p in POLICIES}})
    summary, paired = {}, {}
    for p in POLICIES:
        rs = [r[p] for r in rows]
        metrics = {k: mean(r[k] for r in rs) for k in ("solved", "energy", "attempts", "failed_attempts",
                                                          "probes", "novel_pairs", "positive_novel_pairs",
                                                          "recoveries", "evidence_per_tick")}
        metrics["penalized_time"] = mean(r["time"] if r["solved"] else TIME for r in rs)
        bs = [r["brier"] for r in rs if r["brier"] is not None]
        metrics["brier"] = mean(bs) if bs else None
        summary[p] = metrics
        diffs = [int(r[p]["solved"]) - int(r["feedback"]["solved"]) for r in rows]
        paired[p] = {"delta": mean(diffs), "win": diffs.count(1), "loss": diffs.count(-1),
                     "tie": diffs.count(0), "interval95": paired_interval(diffs)}
    return {"configuration": {"family": family, "seed": seed, "trials": trials, "time": TIME,
                              "energy": ENERGY, "goal": GOAL},
            "summary": summary, "paired_vs_feedback": paired, "episodes": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=91000)
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--family", choices=(*FAMILIES, "all"), default="all")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    families = FAMILIES if args.family == "all" else (args.family,)
    data = {f: benchmark(args.seed, args.trials, f, args.trace) for f in families}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({f: {"summary": r["summary"], "paired_vs_feedback": r["paired_vs_feedback"]}
                      for f,r in data.items()}, indent=2))


if __name__ == "__main__":
    main()
