"""A symbolic experiment in context-dependent benefit and hazard.

Inspired by learning that a phenomenon can have both useful and harmful
effects. The fictional states and actions do not encode physical distances,
temperatures, instructions, or real-world decision rules.
"""
from __future__ import annotations

from argparse import ArgumentParser
from collections import defaultdict, deque
import json
from pathlib import Path
from random import Random
from statistics import mean

from .core import AdaptiveAgent, Decision, Feedback, Observation
from .experience import SCHEMA_VERSION, make_event, replay_document

STATES = ("resource_needed", "resource_sufficient")
OPTIONS = ("high_exposure", "moderate_exposure", "no_exposure")
# Simulation-only hidden parameters: (benefit, hazard). These unitless numbers
# are chosen to illustrate opposing trade-offs, never to model an actual fire.
PARAMETERS = {
    "resource_needed": ((.25, .55), (.43, .08), (.00, .00)),
    "resource_sufficient": ((.05, .55), (.05, .16), (.00, .00)),
}


class ContextualExperienceAgent(AdaptiveAgent):
    """Adds transparent component estimates to the existing adaptive policy.

    The policy learns from the normalized utility it observes. In parallel,
    chosen-action experience records both benefit and hazard so the decision
    report can show *why* the same action has different learned value in each
    state. Unobserved components remain unknown instead of invented.
    """

    def __init__(self, window: int = 60, exploration: float = .2):
        super().__init__(window, exploration)
        self.components: dict[str, deque] = defaultdict(deque)

    def learn(self, obs: Observation, decision: Decision, feedback: Feedback) -> None:
        super().learn(obs, decision, feedback)
        samples = self.components[obs.context]
        clock = self.context_count[obs.context]
        samples.append((clock, decision.action, feedback.outcome, feedback.cost))
        while samples and clock - samples[0][0] >= self.window:
            samples.popleft()

    def decide(self, obs: Observation) -> Decision:
        decision = super().decide(obs)
        samples = self.components[obs.context]
        enriched = []
        for option in decision.alternatives:
            outcomes = [row for row in samples if row[1] == option["action"]]
            enriched.append(dict(option,
                estimated_benefit=round(mean(row[2] for row in outcomes), 5) if outcomes else None,
                estimated_hazard=round(mean(row[3] for row in outcomes), 5) if outcomes else None))
        return Decision(decision.action, tuple(enriched))


def feedback_for(state: str, action: str, rng: Random) -> Feedback:
    """Generate selected-action feedback within a fictional bounded world."""
    benefit, hazard = PARAMETERS[state][OPTIONS.index(action)]
    # Small noise on nonzero components; the no-exposure control is exact.
    if benefit:
        benefit = max(0.0, benefit + rng.uniform(-.025, .025))
    if hazard:
        hazard = max(0.0, hazard + rng.uniform(-.025, .025))
    utility = min(1.0, max(0.0, .5 + benefit - hazard))
    return Feedback(round(benefit, 5), round(hazard, 5), round(utility, 5))


def run_intuition(seed: int = 71, steps: int = 160, *, capture_experience: bool = False) -> dict:
    """Train on alternating symbolic states, then query both without learning.

    No forecast accesses the hidden parameter table. Calls to feedback_for
    occur only for selected actions in a completely simulated environment.
    """
    if steps < 2:
        raise ValueError("steps must be at least two")
    agent = ContextualExperienceAgent()
    rng = Random(seed)
    events = []
    for step in range(steps):
        state = STATES[step % len(STATES)]
        obs = Observation(step, state, OPTIONS)
        choice = agent.decide(obs)
        feedback = feedback_for(state, choice.action, rng)
        if capture_experience:
            hypothesis_id = f"hypothesis-{step + 1}"
            reference = f"symbolic-intuition:seed={seed}:step={step + 1}"
            events.append(make_event(hypothesis_id, "imagined", state, list(choice.alternatives),
                choice.action, provenance_reference=reference))
            events.append(make_event(f"simulation-{step + 1}", "simulated", state, list(choice.alternatives),
                choice.action, feedback, parent_hypothesis_id=hypothesis_id,
                provenance_reference=reference))
        agent.learn(obs, choice, feedback)
    probes = {}
    for state in STATES:
        decision = agent.decide(Observation(steps, state, OPTIONS))
        probes[state] = {"selected_action": decision.action,
                         "alternatives": list(decision.alternatives)}
    result = {
        "configuration": {"seed": seed, "steps": steps, "window": agent.window,
                          "exploration": agent.exploration, "utility_rule": "clip(0.5 + benefit - hazard, 0, 1)"},
        "probes": probes,
        "context_dependent_choice": probes[STATES[0]]["selected_action"] != probes[STATES[1]]["selected_action"],
        "scope": "symbolic simulation only; neither real-world guidance nor biological instinct",
    }
    if capture_experience:
        document = {"schema_version": SCHEMA_VERSION, "events": events}
        result["experience_document"] = document
        result["experience_replay"] = replay_document(document)
    return result


def main() -> None:
    parser = ArgumentParser(description="Run a contextual benefit/hazard learning example.")
    parser.add_argument("--seed", type=int, default=71)
    parser.add_argument("--steps", type=int, default=160)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--experience-log", type=Path, help="write the versioned hypothesis/experience JSON document")
    args = parser.parse_args()
    try:
        result = run_intuition(args.seed, args.steps, capture_experience=bool(args.experience_log))
        if args.experience_log:
            args.experience_log.parent.mkdir(parents=True, exist_ok=True)
            args.experience_log.write_text(json.dumps(result.pop("experience_document"), indent=2) + "\n", encoding="utf-8")
        payload = json.dumps(result, indent=2) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(payload, encoding="utf-8")
        print(payload, end="")
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
