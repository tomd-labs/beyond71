"""Simulation, agents, and experiment harness.

No external data or model APIs are used. The agent receives an observable
context, possible actions, and feedback on its selected action only.
"""
from __future__ import annotations
from collections import defaultdict, deque
from dataclasses import dataclass, asdict
from math import log, sqrt
from random import Random
from statistics import mean
from typing import Iterable

ACTIONS = ("conserve", "investigate", "experiment", "collaborate", "reconfigure")
CONTEXTS = ("scarcity", "ambiguity", "opportunity")
# Synthetic utilities per action in each observable context. A second regime
# changes the hidden mapping, requiring renewed exploration.
MEANS = (
    ((.74, .48, .22, .39, .31), (.29, .79, .43, .61, .38), (.25, .43, .83, .62, .44)),
    ((.46, .28, .51, .77, .32), (.25, .37, .52, .44, .81), (.27, .58, .39, .79, .52)),
)

@dataclass(frozen=True)
class Observation:
    step: int
    context: str
    options: tuple[str, ...] = ACTIONS

@dataclass(frozen=True)
class Feedback:
    outcome: float
    cost: float
    utility: float

@dataclass(frozen=True)
class Decision:
    action: str
    alternatives: tuple[dict, ...]

class Simulation:
    """A deliberately synthetic, non-physical sequential decision task."""
    def __init__(self, seed: int, steps: int = 71, drift: bool = True):
        if steps < 1:
            raise ValueError("steps must be positive")
        self.seed, self.steps, self.drift = seed, steps, drift
        rng = Random(seed)
        self.contexts = tuple(CONTEXTS[rng.randrange(len(CONTEXTS))] for _ in range(steps))
        # Counterfactual noise streams are precomputed so both agents encounter
        # precisely the same scenario for each seed.
        self.noise = tuple(tuple(rng.uniform(-.12, .12) for _ in ACTIONS) for _ in range(steps))

    def regime(self, step: int) -> int:
        return int(self.drift and step >= self.steps // 2)

    def observe(self, step: int) -> Observation:
        return Observation(step, self.contexts[step])

    def expected(self, step: int, action: str) -> float:
        return MEANS[self.regime(step)][CONTEXTS.index(self.contexts[step])][ACTIONS.index(action)]

    def feedback(self, step: int, action: str) -> Feedback:
        i = ACTIONS.index(action)
        # Utility explicitly trades off outcome against cost; there is no
        # binary "correct/incorrect" label.
        cost = (.07, .11, .16, .12, .19)[i]
        utility = min(1.0, max(0.0, self.expected(step, action) + self.noise[step][i]))
        return Feedback(round(utility + cost, 5), cost, round(utility, 5))

class FixedAgent:
    """A static policy; it never adapts from outcomes."""
    def decide(self, obs: Observation) -> Decision:
        fixed = {"scarcity": "conserve", "ambiguity": "investigate", "opportunity": "experiment"}
        return Decision(fixed[obs.context], tuple(
            {"action": a, "score": float(a == fixed[obs.context]), "reason": "fixed rule"} for a in obs.options
        ))

    def learn(self, obs: Observation, decision: Decision, feedback: Feedback) -> None:
        pass

class AdaptiveAgent:
    """Sliding-window contextual UCB, with explicit uncertainty and evidence.

    Memories are local to each context/action and expire on a context clock.
    Only choices actually taken produce evidence.
    """
    def __init__(self, window: int = 24, exploration: float = .25):
        if window < 1 or exploration < 0:
            raise ValueError("window must be positive and exploration nonnegative")
        self.window, self.exploration = window, exploration
        self.history: dict[str, deque] = defaultdict(deque)
        self.context_count: dict[str, int] = defaultdict(int)

    def decide(self, obs: Observation) -> Decision:
        elapsed = self.context_count[obs.context]
        # Remove stale observations so obsolete assumptions have less weight.
        samples = self.history[obs.context]
        while samples and elapsed - samples[0][0] >= self.window:
            samples.popleft()
        n_total = len(samples)
        alternatives = []
        for a in obs.options:
            outcomes = [x[2] for x in samples if x[1] == a]
            n = len(outcomes)
            estimate = mean(outcomes) if n else .5
            uncertainty = .5 if not n else sqrt(log(n_total + 2) / n)
            score = estimate + self.exploration * uncertainty
            # Unobserved options receive priority. Equal scores are
            # resolved deterministically by the declared option order.
            alternatives.append({"action": a, "observations": n,
                                 "estimated_utility": round(estimate, 5),
                                 "uncertainty": round(uncertainty, 5),
                                 "score": round(score, 5),
                                 "reason": "untested alternative" if not n else "observed utility + exploration bonus"})
        untested = [a for a in alternatives if a["observations"] == 0]
        candidates = untested or alternatives
        choice = max(candidates, key=lambda a: (a["score"], -obs.options.index(a["action"])))
        return Decision(choice["action"], tuple(alternatives))

    def learn(self, obs: Observation, decision: Decision, feedback: Feedback) -> None:
        self.context_count[obs.context] += 1
        self.history[obs.context].append((self.context_count[obs.context], decision.action, feedback.utility))

def run_episode(sim: Simulation, agent, *, trace: bool = False) -> dict:
    """Evaluation-only oracle never enters agent inputs."""
    rewards, regrets, actions, rows = [], [], set(), []
    for t in range(sim.steps):
        obs = sim.observe(t)
        decision = agent.decide(obs)
        if decision.action not in obs.options:
            raise ValueError("agent selected unavailable action")
        feedback = sim.feedback(t, decision.action)
        agent.learn(obs, decision, feedback)
        expected = sim.expected(t, decision.action)
        regret = max(sim.expected(t, a) for a in obs.options) - expected
        rewards.append(feedback.utility)
        regrets.append(regret)
        actions.add(decision.action)
        if trace:
            rows.append({"step": t + 1, "context": obs.context, "action": decision.action,
                         "alternatives": list(decision.alternatives), "feedback": asdict(feedback),
                         "evaluation_regret": round(regret, 5)})
    boundary = sim.steps // 2
    result = {"mean_utility": round(mean(rewards), 5), "total_utility": round(sum(rewards), 5),
              "mean_regret": round(mean(regrets), 5), "distinct_actions": len(actions),
              "first_half_utility": round(mean(rewards[:boundary] or rewards), 5),
              "second_half_utility": round(mean(rewards[boundary:]), 5)}
    if trace:
        result["trace"] = rows
    return result

def experiment(seeds: Iterable[int], steps: int = 71, drift: bool = True,
               window: int = 24, exploration: float = .25, trace: bool = False) -> dict:
    if steps < 2:
        raise ValueError("steps must be at least 2")
    seeds = list(seeds)
    if not seeds:
        raise ValueError("provide at least one seed")
    results = []
    for seed in seeds:
        sim = Simulation(seed, steps, drift)
        results.append({"seed": seed, "fixed": run_episode(sim, FixedAgent(), trace=trace),
                        "adaptive": run_episode(sim, AdaptiveAgent(window, exploration), trace=trace)})
    metrics = ("mean_utility", "mean_regret", "distinct_actions", "first_half_utility", "second_half_utility")
    summary = {name: {k: round(mean(r[name][k] for r in results), 5) for k in metrics}
               for name in ("fixed", "adaptive")}
    summary["adaptive_minus_fixed_utility"] = round(summary["adaptive"]["mean_utility"] - summary["fixed"]["mean_utility"], 5)
    summary["adaptive_win_fraction"] = round(mean(r["adaptive"]["mean_utility"] > r["fixed"]["mean_utility"] for r in results), 5)
    return {"configuration": {"steps": steps, "seeds": seeds, "drift": drift, "window": window,
                              "exploration": exploration}, "summary": summary,
            "episodes": results}
