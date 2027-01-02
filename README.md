# Beyond71 — Adaptive decisions when no instructions exist

> **Open experiment · Grok 5 and AI agent reliability**  
> Can an agent change its plan after a timeout without publishing twice? [Try the simulation and see the ranking method](https://tomdlabs.com/research/beyond71/grok-5/) · [Demo source](experiments/grok-5/index.html) · [Run Grok 5 #9](https://github.com/tomd-labs/beyond71/issues/9) · [Compare another model #10](https://github.com/tomd-labs/beyond71/issues/10)  
> Community trials welcome. No verified model scores yet.

[Beyond71 CASE 04 — TOMD Labs](https://tomdlabs.com/research/beyond71/) · [Research notes and experiment](https://tomdlabs.com/research/beyond71/research-notes/) · [Try Magic Link](https://tomdlabs.com/magic-link/) · [Contribute to research](https://github.com/tomd-labs/beyond71/issues)

![Beyond71: a maze with alternate paths and the words The goal is defined. The way is discovered.](docs/assets/beyond71-cover.jpg)

**An unexpected situation. No predefined instructions. What happens next?**

Beyond71 is an open research prototype exploring how existing decision systems can adapt when an event was not anticipated. It investigates experience-based judgment, alternative generation, and revision from observed outcomes rather than assuming a predefined response exists.

> **Intelligence Through Experience.** Beyond71 explores how imagined alternatives become testable hypotheses, then examines which ones deserve our trust.

[Experiment Studio](https://tomd-labs.github.io/beyond71/lab/) · [Live demo](https://tomd-labs.github.io/beyond71/demo/) · [Latest experiment](docs/escape-experiment.md) · [New research framework](docs/open-context-improvisation.md) · [Research roadmap](docs/roadmap.md) · [Join the discussion](https://github.com/tomd-labs/beyond71/discussions/4)

[Documentation Wiki](https://github.com/tomd-labs/beyond71/wiki) · [Public project board](https://github.com/users/tomd-labs/projects/1) · [Install Beyond71 0.4.0](https://github.com/tomd-labs/beyond71/pkgs/container/beyond71) · [Security policy](SECURITY.md) · [Privacy and research data](PRIVACY.md)

## Start here

| I want to… | Go here |
| --- | --- |
| Try the idea in my browser | [Interactive experience lab](https://tomd-labs.github.io/beyond71/demo/) |
| See what actually worked (and what did not) | [The Last 71 Seconds](docs/escape-experiment.md) and [synthetic café experiment](docs/cafe-experiment.md) |
| Design a reliability test | Start with [three agent workflows](https://tomdlabs.com/ai-agents/), try [four calendar test cases](https://tomdlabs.com/ai-agent-testing/) and [verify the outcome after a run](https://tomdlabs.com/ai-agent-monitoring/). |
| Reproduce the experiments | [Three-minute quickstart](#three-minute-quickstart) or [container package instructions](docs/container-package.md) |
| Follow current research | [Wiki](https://github.com/tomd-labs/beyond71/wiki) and [public project board](https://github.com/users/tomd-labs/projects/1) |
| Read research articles connected to reproducible experiments | [Research journal](docs/research-journal.md) |
| Help build the next experiment | [Experiment challenge](docs/experiment-challenge.md), [contributing guide](CONTRIBUTING.md), [uncertainty calibration issue](https://github.com/tomd-labs/beyond71/issues/3) |

**Open research question:** When does artificial imagination improve a decision, and when does it introduce noise? Our latest synthetic benchmark suggests the answer depends on context and uncertainty. We invite reproducible experiments and counterexamples, not just positive results.

A child can learn that fire may hurt when touched, yet also associate warmth with a different situation when cold. The same phenomenon has benefits and hazards depending on context. Beyond71 explores how an AI-like decision system could build a measurable, experience-based approximation of that contextual judgment, rather than classify every option as universally good or bad. This analogy is conceptual, not guidance about actual fire, distance, or survival.

The name retains Project 71's origin: inspired by a reported 71-day survival experience in the Australian outback, and the broader idea of adaptation under uncertainty. The prototype does not simulate human survival or claim biological instinct, sentience, or general intelligence.

[![Beyond71 benchmark — paired comparison of fixed and adaptive policies](examples/benchmark.svg)](examples/benchmark.html)

**[Try the live interactive browser demo](https://tomd-labs.github.io/beyond71/demo/)** — choose a context, imagine an action, execute synthetic feedback, and download a versioned experience log.

[Download the standalone benchmark report](examples/benchmark.html) and open it locally in a browser. No network, API, or installation is required to view it.

## Interactive Experiment Studio

[Run a reproducible paired experiment in your browser](https://tomd-labs.github.io/beyond71/lab/): choose scenario, seed, time horizon, trials and reference policies, inspect paired differences and export JSON. The Studio uses a separate deterministic synthetic browser engine; its results are not the published Python benchmarks or live model evaluations. [Method and limitations](docs/lab/README.md).

## What is implemented

- A reproducible synthetic decision benchmark with fixed and experience-adaptive policies, drift, stationary control, and paired metrics.
- A **contextual intuition** experiment that learns separate benefit and hazard estimates for symbolic actions, including uncertainty.
- A **versioned JSON experience substrate** that records situations, alternatives, imagined hypotheses, feedback, and provenance; replay excludes untested hypotheses from evidence.
- A standalone visual benchmark report with three paired comparisons, per-seed differences, explicit limitations, and the contextual experiment.
- A dependency-free browser demo with reproducible seeded interactions and JSON export. Open `docs/demo/index.html` directly or use a static server.
- A growing regression test suite and contributor-oriented research roadmap.

## CASE 02 — Beyond Money: autonomous value creation

[Read the new research case](docs/case-02-value-creation.md) and [reproduce the pilots](examples/case02/). Two deterministic local prototypes investigate evidence-grounded artifacts. The first separates six fictional claims (3 supported, 2 contradicted, 1 unverified). The second passes five narrow numeric-provenance checks, but a follow-up diagnostic falsely accepts four of seven deliberately invalid statements. The report publishes these failures, raw fixtures, code and a proposed held-out autonomous-agent evaluation. No live-model autonomy, commercial demand or revenue is demonstrated.

## New research framework: Open-Context Improvisation

**The goal is defined. The way is discovered.** [Read the research note](docs/open-context-improvisation.md): a qualitative analysis of premature interpretation, initiative, active perception and adaptation, linked to reproducible synthetic results and proposed experiments on cross-environment transfer and conversational context. Two follow-up pilots now have reproducible results: [cross-family improvisation](docs/transfer-experiment.md) (700 matched synthetic worlds) and [conversational context](docs/dialogue-experiment.md) (56 synthetic action-label cases). Both report negative results; the dialogue pilot is a reference-policy benchmark, not an LLM or human evaluation.

## Model-response evaluation protocol

[Evaluate real model responses](docs/dialogue-model-evaluation.md): a provider-neutral, versioned harness with 56 synthetic held-out challenge cases, separated scoring labels, matched prompts and blinded rating support. An exploratory same-family smoke check ingested three valid responses for **one case**, out of 48 planned pilot requests; it is not a confirmatory model comparison. Independent replication is still needed.

**New, measured local-model pilots (26 December):** [unconstrained pilot](docs/dialogue-local-model-pilot.md) and [structured-output follow-up](docs/dialogue-local-schema-pilot.md). Two cached 3B checkpoints (Qwen2.5 and Llama 3.2) answered 96 matched synthetic requests in each protocol. Without schema constraints, only 7/96 were strict-valid and 6/96 matched the authored action label. With JSON schema constraints, 96/96 were valid and 60/96 matched. This is an observed improvement in format compliance on the same cases, not proof of general reasoning or independent replication. Adaptive instructions were not consistently better across checkpoints. All raw results, code, frozen conditions, and failures are preserved.

## Two new controlled studies

- [Clue reliability](docs/reliability-experiment.md): 2,000 matched condition runs on two disjoint seed batches, isolating clue reliability. Adaptive prior helps at high reliability and hurts at chance or misleading reliability; intermediate results are inconclusive.
- [Clarification cost](docs/clarification-experiment.md): 68 new synthetic cases, 340 reference-policy decisions. A margin policy reduces unsupported guesses but adds unnecessary questions; neither approach wins universally. Both studies report exact reproducibility and limitations, not live-model evidence.

## New experiment: The Last 71 Seconds

[Explore the compositional improvisation benchmark](docs/escape-experiment.md). There is no scripted solution: the agent generates combinations of available abstract symbols and learns from their actual simulated effects. All four policies share the same time and resource budgets. A horizon variant forecasts future access loss from public dynamics and compares two moves rather than one.

Across 100 held-out paired worlds per condition, immediate imagination solved 84% stationary and 68% drift worlds (feedback-only: 38% and 25%), but only 30% noisy worlds (feedback-only: 37%). The horizon variant did not improve aggregate success. These results test a limited synthetic mechanism, not real emergency survival or general intelligence.

```bash
python3 -m project71.escape --seed 81000 --trials 100 --output reports/escape.json
```

[Raw results](examples/escape-benchmark.json) · [Method, controls, limitations](docs/escape-experiment.md)

## Previous experiment: everyday decisions and artificial imagination

[Explore the synthetic café inventory study](docs/cafe-experiment.md) for [issue #1](https://github.com/tomd-labs/beyond71/issues/1). It compares the existing adaptive policy, an expanded menu, and the exact same expanded menu plus imagined predictions. All three get the same held-out demand schedule and one recorded action per day. Across 100 paired drift trials, imagination improved mean utility by just +0.00262 against the equally sized expanded policy; the narrower baseline still performed better overall. Stationary and noisy controls reveal the cost and limits of extra choices.

```bash
python3 -m project71.cafe --trials 100 --days 71 --output reports/cafe.json
```

The fictional data and results are available in [examples/cafe-benchmark.json](examples/cafe-benchmark.json). Imagined feedback is never treated as actual experience.

## Research principle: improve on what already exists

Beyond71 begins with a working baseline, not a blank slate. The objective is to use experience to discover *measurable improvement* while preserving the same constraints and evaluation objective.

1. **Observe** the existing solution and its failure modes.
2. **Generate alternatives** and record the context that makes them plausible.
3. **Predict** the expected utility, benefit, hazard and uncertainty.
4. **Test** a selected hypothesis against the same objective, data, and constraints as the baseline.
5. **Compare and document** paired outcomes, costs, where the new approach fails, and where it improves.
6. **Retain useful lessons** as source-separated experience; keep untested alternatives as hypotheses.

The paired fixed-versus-adaptive benchmark is the first concrete expression of this workflow. An improvement claim is tied to its experimental conditions; it is not a universal claim. Later experiments may build on existing solutions only where source provenance and licenses permit; unrelated projects are references, not copied implementations.

## Research question

Can an existing decision system navigate an unexpected situation without predefined instructions by observing outcomes, considering alternatives, and revising its beliefs?

A conventional fixed policy maps each input context to a predetermined action. An adaptive policy keeps observations of previous outcomes, estimates the utility and uncertainty associated with each available action, and balances what has worked with exploring alternatives. Its knowledge changes as experience accumulates.

The current milestones deliberately remain small: transparent contextual bandit and symbolic benefit/hazard experiments, not a large language model, autonomous real-world agent, or new general-intelligence architecture.

## Run it

Requirements: Python 3.10 or later. No external packages, credentials, APIs, or datasets.

From the repository root:

```bash
python3 -m project71 --trials 100 --steps 71
python3 -m project71 --seed 71 --trials 1 --steps 71 --trace --output reports/trace.json
python3 -m project71 --trials 100 --steps 71 --stationary
python3 -m project71.report --output reports/benchmark.html --svg reports/benchmark.svg
python3 -m project71.intuition --experience-log reports/experience.json --output reports/intuition.json
python3 -m project71.experience examples/experience-v1.json
python3 -m unittest discover -s tests -v
```

Existing `project71` Python imports and CLI still work after the Beyond71 rebrand. Run a longer experiment with `--steps 200` or vary `--window` and `--exploration`. The CLI can save the full run configuration, episode metrics, and optionally a detailed decision trace as JSON. See `python3 -m project71 --help`.

## Browser experience lab

Open `docs/demo/index.html` from the cloned checkout in any modern browser, with no backend needed. Alternatively, serve the documentation directory locally:

```bash
python3 -m http.server 8000 --directory docs --bind 127.0.0.1
```

Then visit `http://127.0.0.1:8000/demo/`. The JavaScript simulation uses its own deterministic random stream; the embedded benchmark figures are the previously measured Python results, not the interactive session. No external network calls are made, and any exported JSON contains synthetic data only. Run its model tests with `node --test docs/demo/engine.test.js`.

## Three-minute quickstart

1. Clone the repository or download its archive and open a terminal in that directory.
2. Run a small benchmark: `python3 -m project71 --trials 10 --steps 71`.
3. Generate a visual report: `python3 -m project71.report --trials 10 --output reports/quickstart.html`, then open the resulting HTML file.
4. Try `python3 -m project71.intuition` to see how the same abstract option acquires different utility estimates in different contexts.

For a guided next step, try the [reproducible experiment challenge](docs/experiment-challenge.md). You do not need a paid model, an account beyond GitHub, or a dataset.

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

## Contextual intuition: beyond a binary label

The symbolic example uses two contexts (resource needed / resource sufficient) and three abstract exposure choices. There are no physical units or actual distances. The simulator generates unitless benefit and hazard observations only for the choice taken. The agent stores these two components separately, estimates normalized utility and uncertainty, and compares the alternatives in each context.

```text
utility = clip(0.5 + observed_benefit - observed_hazard, 0, 1)
```

With the default seed 71 and 160 synthetic interactions, the agent selects moderate symbolic exposure when the resource is needed, and no exposure when it is sufficient. The estimated utility for the same moderate option is **0.84601 versus 0.38466** across the two contexts; the report includes remaining uncertainty and evidence counts. The tests repeat this across five independent seeds. These are measurements from a deliberately constructed environment, not an assertion of learned real-world fire expertise.

## JSON as an experience substrate

Learning does not have to start from a visual image. A situation can be described symbolically, textually, or hypothetically. Beyond71 uses a versioned JSON record to represent what the policy considers, predicts, and has actually recorded.

- [Experience schema v1](schemas/experience-v1.schema.json): formal JSON Schema with event kind, situation/context, candidate actions, expected benefit/hazard/utility, uncertainty, observed feedback, and provenance.
- [Synthetic example](examples/experience-v1.json): generated by executing four steps of the contextual experiment; four imagined planning records and four recorded simulation events.
- `python3 -m project71.experience examples/experience-v1.json` validates the document and summarizes evidence separately by source.

An imagined or hypothetical record is a proposal with no observed feedback. A subsequent executed simulation can link the hypothesis and record its outcome in that simulated context. The replay method excludes imagined records from evidence counts, rejects a hypothesis with feedback, and never combines simulated with external observations. The word “recorded” establishes the record's status, not independent proof of external factual truth. Real observation verification and secure ingestion are future work.

## Architecture

```text
project71/
  __init__.py        Package/version
  __main__.py        Command-line experiment and JSON export
  core.py            Synthetic environment, fixed and adaptive agents, metrics
  report.py          Standalone HTML and SVG benchmark reporting
  intuition.py       Context-dependent benefit/hazard simulation
  experience.py      Versioned experience records, validation, replay
  cafe.py            Paired fictional demand and counterfactual exploration
tests/
  test_core.py       Determinism, learning, memory, alternatives and bounds
  test_report.py     Paired differences, honest control, report entry point
  test_intuition.py  Context-sensitive learned estimates
  test_experience.py Evidence provenance and hypothesis exclusion
  test_cafe.py       Paired action budget, counterfactual ablation and replay
schemas/
  experience-v1.schema.json  Machine-readable event format
examples/
  benchmark.json    Versioned summary of deterministic experiment runs
  benchmark.svg     README-ready visual overview
  benchmark.html    Downloadable standalone report
  experience-v1.json Generated symbolic experience log
  cafe-benchmark.json Three-scenario synthetic café summary
```

## Boundaries and next milestones

This prototype is deterministic conditional on a chosen seed and its pseudorandom stream. It uses hand-specified artificial contexts/actions and a simple learning algorithm. It cannot yet generate truly novel actions, reason about a real situation, autonomously build knowledge of the world, establish external facts, or demonstrate consciousness. It intentionally avoids external tools and personal information.

Next research milestones:

- Compare fixed, random, recency-weighted, and change-point-aware policies across multiple simulated reward maps.
- Move from fixed options to constrained generation of candidate actions, with explicit uncertainty and hypothesis records.
- Introduce independent validation of claimed improvement, including unseen task families and uncertainty calibration.
- Add longitudinal dashboard traces for policy changes, hypotheses, feedback, and uncertainty beyond the current paired-report milestone.
- Extend the JSON substrate with independently verified outcomes and a way to propose novel, testable hypotheses.

Beyond71 is an exploration of how to design measurable experiments on experience-driven adaptation. Evaluation criteria and limitations are part of the project, not afterthoughts.

## Contributing

Ideas, reproducible bug reports, experimental results and pull requests are welcome. See the [research roadmap](docs/roadmap.md) and [contributor guide](CONTRIBUTING.md). Please use synthetic or appropriately authorized data, and explain the test evidence and limitations of changes. The project code and documentation are licensed under the [MIT License](LICENSE). This license does not grant rights to any third-party content or to real personal data.

## Research and commercial roadmap

Beyond71’s public research code and documentation remain under the [MIT License](LICENSE), including commercial use under its terms. Future independently developed commercial products, services and optional extensions may be offered under separate terms. Any such terms will not restrict rights already granted by the MIT License. A commercial product is not yet available; no payment, token, or marketplace integration is implemented. The new cover illustration is a separate visual asset; rights in it, to the extent protected by applicable law, are reserved. This notice does not restrict MIT-licensed code or documentation.
