# Project 71 — Experience, uncertainty, adaptation

**A research prototype exploring how a decision system can learn to adapt from the consequences of its own choices, instead of reducing every situation to a yes/no classification.**

Named for a reported 71-day survival experience in the Australian outback, Project 71 takes the idea of adaptation under uncertainty as inspiration. It does not simulate human survival, provide survival advice, or claim human intelligence.

## Research question

Can a system that observes outcomes, considers alternatives, and revises its beliefs make better decisions when a previously successful strategy stops working?

A conventional fixed policy maps each input context to a predetermined action. An adaptive policy keeps observations of previous outcomes, estimates the utility and uncertainty associated with each available action, and balances what has worked with exploring alternatives. Its knowledge changes as experience accumulates.

This first milestone is deliberately small: a transparent contextual multi-armed bandit experiment, not a large language model, autonomous real-world agent, or new general-intelligence architecture.

## Run it

Requirements: Python 3.10 or later. No external packages, credentials, APIs, or datasets.

From the repository root:

```bash
python3 -m project71 --trials 100 --steps 71
python3 -m project71 --seed 71 --trials 1 --steps 71 --trace --output reports/trace.json
python3 -m project71 --trials 100 --steps 71 --stationary
python3 -m unittest discover -s tests -v
```

Run a longer experiment with `--steps 200` or vary `--window` and `--exploration`. The CLI can save the full run configuration, episode metrics, and optionally a detailed decision trace as JSON. See `python3 -m project71 --help`.

## How it works

1. **Observe.** A seeded artificial environment presents one of three observable contexts (scarcity, ambiguity, opportunity) across repeated decision steps.
2. **Generate alternatives.** Each context offers five abstract, non-binary options: conserve, investigate, experiment, collaborate, and reconfigure.
3. **Assess.** The adaptive policy estimates an option's utility from previous selected outcomes in that context, with a bonus reflecting imperfect evidence.
4. **Act.** Untested options receive exploration priority. Otherwise, the policy selects the option with maximum estimated utility plus an uncertainty bonus.
5. **Learn.** The selected option returns a continuous outcome and cost. Net utility is recorded in context-specific experience memory; stale evidence expires.
6. **Re-evaluate.** At the next comparable observation, the decision scores are calculated anew.

The environment's hidden reward mapping changes halfway through each default episode. The agents do not observe this hidden regime. Only the evaluation harness uses the hidden reward mapping for regret, and both agents see the same synthetic contexts and noise for each seed.

### Explicit mathematical rule

For context \(c\) and action \(a\), retain at most the last \(W\) context observations. Estimate utility as the mean of recorded selected-action outcomes, or use a neutral value 0.5 without observations. For observed actions, the exploration bonus is

```text
score(c, a) = observed_mean(c, a) + beta * sqrt(log(N_c + 2) / n_c,a)
```

Here \(N_c\) counts retained observations in the context and \(n_{c,a}\) those for the particular action. The untested-action rule and sliding window are simple design choices, not claims of a statistically calibrated confidence interval.

The fixed comparator is purposely strong: its deterministic action map is optimal under the initial environment regime. It does not alter the map after feedback. The resulting comparison isolates trade-offs between starting with a useful rule and adapting when its assumptions become obsolete.

## Initial measured results

All rows use 100 independent trials with seeds 71–170. Each trial resets both agents. These are held-out simulation seeds after a small development sweep (seeds 0–29) used to select the default \(W=24\), \(\beta=0.25\). Exact parameters and summary metrics are in [examples/benchmark.json](examples/benchmark.json).

| Scenario | Fixed mean utility | Adaptive mean utility | Adaptive win fraction |
|---|---:|---:|---:|
| 71 steps; hidden change | 0.59369 | 0.63530 | 95% |
| 71 steps; stationary | 0.78606 | 0.69051 | 0% |
| 200 steps; hidden change | 0.59675 | 0.67646 | 100% |

On the primary 71-step drift scenario, first-half utility is lower for the learning policy (0.64084 versus 0.78587), while after the hidden change it is higher (0.62991 versus 0.40684). Mean oracle-based regret is 0.15132 versus 0.19376. The result is not universal: with no regime change, the already-optimal fixed policy wins; even in the drifting simulation, individual runs can favor the fixed policy. The benefit comes from responding to change, not from being "smarter" in every circumstance.

Definitions:
- **Mean utility:** average net outcome across selected actions, on the normalized synthetic 0–1 scale.
- **Mean regret:** difference between the evaluator's best expected action for that step and the selected action's expected utility; lower is better.
- **Win fraction:** fraction of paired trials where adaptive mean utility is strictly higher.
- **Distinct actions:** count of different options selected; diversity is descriptive, not inherently desirable.

## Architecture

```text
project71/
  __init__.py        Package/version
  __main__.py        Command-line experiment and JSON export
  core.py            Synthetic environment, fixed and adaptive agents, metrics
tests/
  test_core.py       Determinism, learning, memory, alternatives and bounds
examples/
  benchmark.json    Versioned summary of deterministic experiment runs
```

## Boundaries and next milestones

This prototype is deterministic conditional on a chosen seed and its pseudorandom stream. It uses hand-specified artificial contexts/actions and a simple learning algorithm. It cannot generate truly novel actions, reason about a real situation, autonomously build knowledge of the world, or demonstrate consciousness. It intentionally avoids external tools and personal information.

Next research milestones:

- Compare fixed, random, recency-weighted, and change-point-aware policies across multiple simulated reward maps.
- Move from fixed options to constrained generation of candidate actions, with explicit uncertainty and hypothesis records.
- Introduce independent validation of claimed improvement, including unseen task families and uncertainty calibration.
- Add an experiment dashboard showing policy changes, alternatives, and feedback over time.

Project 71 is an exploration of how to design measurable experiments on experience-driven adaptation. Evaluation criteria and limitations are part of the project, not afterthoughts.

## Contributing

Ideas, reproducible bug reports, experimental results and pull requests are welcome. Please use synthetic or appropriately authorized data, and explain the test evidence and limitations of changes. This is an early research project; no permissive redistribution license is granted at this stage.
