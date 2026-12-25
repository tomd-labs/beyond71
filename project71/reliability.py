"""Controlled clue-reliability sweep with matched synthetic worlds."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import random
from statistics import mean

LEVELS = (0.0, .25, .5, .75, 1.0)
SCENARIOS = ("stationary", "drift")
POLICIES = ("cue_only", "feedback", "fixed_prior", "adaptive_prior", "zero_prior")
CUE_SALT = 0x71C0A5
DEV_SEED = 93000
EVALUATION_SEEDS = (94000, 95000)
N_CONTEXTS, N_ACTIONS = 3, 4
WINDOW = 12


@dataclass(frozen=True)
class Step:
    context: int
    expected: tuple[float, ...]
    feedback: tuple[float, ...]


@dataclass(frozen=True)
class World:
    costs: tuple[float, ...]
    initial: tuple[tuple[float, ...], ...]
    steps: tuple[Step, ...]


def clamp(x):
    return max(0.0, min(1.0, x))


def world_for(seed, horizon, scenario):
    """Latent environment generated independently of clue reliability/policy."""
    if scenario not in SCENARIOS or horizon < 2:
        raise ValueError("invalid world configuration")
    rng = random.Random(seed)
    costs = tuple(rng.uniform(.04, .20) for _ in range(N_ACTIONS))
    benefits = tuple(tuple(rng.uniform(.30, .95) for _ in range(N_ACTIONS))
                     for _ in range(N_CONTEXTS))
    initial = tuple(tuple(clamp(b - costs[i]) for i, b in enumerate(row)) for row in benefits)
    later = tuple(tuple(clamp(row[(i + 1) % N_ACTIONS] - costs[i]) for i in range(N_ACTIONS))
                  for row in benefits)
    steps = []
    for t in range(horizon):
        c = rng.randrange(N_CONTEXTS)
        expected = (later if scenario == "drift" and t >= horizon // 2 else initial)[c]
        feedback = tuple(clamp(mu + rng.uniform(-.10, .10)) for mu in expected)
        steps.append(Step(c, expected, feedback))
    return World(costs, initial, tuple(steps))


def clues_for(world, seed, reliability):
    """One preferred action per context, using a separate, common cue stream.

    A shared uniform threshold is compared with reliability. When incorrect,
    the same uniformly drawn non-best action is used at every failing level.
    """
    if not 0 <= reliability <= 1:
        raise ValueError("reliability must be in [0,1]")
    rng = random.Random(seed ^ CUE_SALT)
    cues = []
    for expected in world.initial:
        best = max(range(N_ACTIONS), key=expected.__getitem__)
        others = [i for i in range(N_ACTIONS) if i != best]
        u = rng.random()
        wrong = rng.choice(others)
        cues.append(best if u < reliability else wrong)
    return tuple(cues)


def estimate(samples, clue, weight):
    return (sum(samples) + .5 + weight * clue) / (len(samples) + 1 + weight)


def choose(policy, records, preferred, weight):
    if policy == "cue_only":
        return preferred
    scores = [
        estimate(samples, .75 if i == preferred else .40, weight)
        + .25 / math.sqrt(len(samples) + 1)
        for i, samples in enumerate(records)
    ]
    return max(range(N_ACTIONS), key=scores.__getitem__)


def run(world, cues, policy, trace=False):
    """Policy gets a context, public cue, and chosen feedback, never latent effects."""
    if policy not in POLICIES:
        raise ValueError("invalid policy")
    memory = [[[] for _ in range(N_ACTIONS)] for _ in range(N_CONTEXTS)]
    error_neutral = error_prior = .25
    utilities, regrets, errors, weights, history = [], [], [], [], []
    for t, step in enumerate(world.steps):
        c = step.context
        if policy in ("feedback", "zero_prior"):
            weight = 0.0
        elif policy == "adaptive_prior":
            weight = max(0.0, min(3.0, 5 * error_neutral / (error_neutral + error_prior) - 1))
        else:
            weight = 3.0
        a = choose(policy, memory[c], cues[c], weight)
        records = memory[c][a]
        clue = .75 if a == cues[c] else .40
        neutral = estimate(records, clue, 0)
        prior = estimate(records, clue, 3)
        prediction = clue if policy == "cue_only" else estimate(records, clue, weight)
        y = step.feedback[a]
        utilities.append(y)
        regrets.append(max(step.expected) - step.expected[a])
        errors.append((prediction - y) ** 2)
        weights.append(weight)
        error_prior = .8 * error_prior + .2 * abs(prior - y)
        error_neutral = .8 * error_neutral + .2 * abs(neutral - y)
        records.append(y)
        if len(records) > WINDOW:
            records.pop(0)
        if trace:
            history.append({"step": t, "context": c, "action": a, "prediction": prediction,
                            "prediction_provenance": "imagined", "cue": cues[c],
                            "feedback": y, "feedback_provenance": "simulated", "weight": weight})
    split = len(utilities) // 2
    output = {"utility": mean(utilities), "regret": mean(regrets),
              "first_half": mean(utilities[:split]), "second_half": mean(utilities[split:]),
              "prediction_mse": mean(errors), "mean_weight": mean(weights),
              "observations": len(utilities)}
    if trace:
        output["trace"] = history
    return output


def interval(deltas):
    rng = random.Random(0x71B007)
    samples = sorted(mean(rng.choices(deltas, k=len(deltas))) for _ in range(1000))
    return [samples[25], samples[974]]


def summary_for(rows):
    result = {}
    for policy in POLICIES:
        metrics = {k: mean(r["outcomes"][policy][k] for r in rows) for k in (
            "utility", "regret", "first_half", "second_half", "prediction_mse", "mean_weight")}
        ds = [r["delta"][policy] for r in rows]
        metrics.update(delta=mean(ds), interval95=interval(ds),
                       wins=sum(d > 1e-12 for d in ds), losses=sum(d < -1e-12 for d in ds),
                       ties=sum(abs(d) <= 1e-12 for d in ds))
        result[policy] = metrics
    return result


def benchmark(seed, trials, horizon, scenario, trace=False):
    if trials < 1 or horizon < 2:
        raise ValueError("trials must be positive and horizon at least two")
    # Compute every latent world and cue-independent policy once. Reuse both
    # across the reliability levels so paired invariance is structural.
    worlds = [(s, world_for(s, horizon, scenario)) for s in range(seed, seed + trials)]
    neutral = {s: run(w, clues_for(w, s, 0), "feedback", trace) for s, w in worlds}
    controls = {}
    for reliability in LEVELS:
        rows = []
        for s, w in worlds:
            cues = clues_for(w, s, reliability)
            outcomes = {
                p: (neutral[s] if p == "feedback" and not trace else run(w, cues, p, trace))
                for p in POLICIES
            }
            if trace:
                # Feedback trace records the supplied cue but never uses it.
                assert outcomes["feedback"]["utility"] == neutral[s]["utility"]
            correct = sum(c == max(range(N_ACTIONS), key=w.initial[i].__getitem__)
                          for i, c in enumerate(cues))
            rows.append({"seed": s, "correct_initial_cues": correct, "cues": cues,
                         "outcomes": outcomes,
                         "delta": {p: outcomes[p]["utility"] - outcomes["feedback"]["utility"]
                                   for p in POLICIES}})
        controls[str(reliability)] = {"realized_cue_correctness": sum(r["correct_initial_cues"] for r in rows)
                                      / (N_CONTEXTS * trials),
                                      "summary": summary_for(rows), "episodes": rows}
    return {"configuration": {"seed": seed, "trials": trials, "horizon": horizon,
                              "scenario": scenario, "levels": LEVELS,
                              "contexts": N_CONTEXTS, "actions": N_ACTIONS, "memory_window": WINDOW},
            "reliability": controls}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=None, help="Override both reserved batches with custom seed")
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--steps", type=int, default=71)
    parser.add_argument("--scenario", choices=(*SCENARIOS, "all"), default="all")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    scenarios = SCENARIOS if args.scenario == "all" else (args.scenario,)
    seeds = EVALUATION_SEEDS if args.seed is None else (args.seed,)
    data = {str(s): {c: benchmark(s, args.trials, args.steps, c, args.trace) for c in scenarios}
            for s in seeds}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    concise = {s: {c: {level: {"realized_cue_correctness": r["realized_cue_correctness"],
                              "summary": r["summary"]} for level, r in study["reliability"].items()}
                   for c, study in batch.items()} for s, batch in data.items()}
    print(json.dumps(concise, indent=2))


if __name__ == "__main__":
    main()
