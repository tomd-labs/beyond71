# The Last 71 Seconds — compositional improvisation benchmark

Can an agent invent useful combinations under pressure, and can foresight help when opportunities disappear? The fictional scenario imagines a locked room during an imaginary tsunami. **This is not a simulation of water, doors, human survival, or emergency response.** All objects are abstract symbols and all effects are fictional numeric values. Do not use this experiment as real-world emergency guidance.

There is no predefined solution or action path. A synthetic world has seven symbols T1–T7, each with a public fallible numerical signal and a use cost. The agent generates every valid one- and two-symbol composition from currently accessible symbols. The environment assigns hidden per-symbol effects and hidden pair interactions, and returns actual simulated numeric feedback only after a selected composition is executed. Success means accumulating at least 15 units of abstract charge, rather than finding a specific action or matching a hidden combination. A world is not guaranteed solvable.

## Dynamics and fair comparison

- Each policy starts with 71 time ticks, 10 energy units and zero charge. A single symbol costs 7–9 ticks and 1 energy; a pair costs 10–12 ticks and 2 energy. The public cost formula is the same for all policies.
- At tick 35, T1 and T2 stop being accessible. A public phase change also resets already-tested combinations, permitting a new test of any remaining composition. The environment evaluates effects using the phase at the start of each action.
- A selected composition changes charge by hidden effects plus an interaction for pairs, with charge floored at zero. Nonpositive feedback counts as a failed attempt. No policy reads these hidden parameters. All policies receive identical public tokens and use the same generated feasible action set and budgets. They can take differing numbers of actual attempts because action costs, termination and their choices differ.
- Stationary control: symbol effects stay unchanged and initial signals correlate imperfectly with those effects. Drift: symbol effects change after tick 35 and the initial public signals can become misleading. Noisy control: signals are uninformative and effects stay unchanged. The accessibility change is common to all three.

| Policy | What it does |
| --- | --- |
| Fixed rule | Enumerates cheapest available untested compositions, lexicographic tie-break. |
| Feedback-only | Ranks the same compositions using observed phase-specific feedback plus an exploration bonus; public signal weight zero. |
| Immediate imagination | Same feedback rule, additionally uses public signal as a one-observation prior; ranks combinations by predicted charge gain plus exploration bonus per tick. |
| Horizon imagination | Uses the same prior and evidence, forecasts remaining time, energy, availability and feasible next combinations if the candidate is chosen, and ranks two-action predicted gain per tick. It does not observe or update from the hypothetical next outcome. If the predicted first move reaches the goal or no next move fits, falls back to immediate ranking. |

An observation updates only the executed composition's constituent estimates, sharing the observed feedback equally across its members. Since interactions are unknown, this is approximate and can misattribute feedback. Initial signals are not evidence; they are fallible priors. The exploration bonus is not a calibrated confidence interval. On a phase change, the current implementation deliberately ignores historical-phase evidence. We compare horizon vs immediate ranking, not an omniscient planner. The lookahead knows the public access schedule, not future effects.

## Reproduce the study

```bash
python3 -m project71.escape --seed 81000 --trials 100 --output reports/escape.json
python3 -m project71.escape --seed 81000 --trials 1 --scenario drift --trace --output reports/escape-trace.json
python3 -m unittest discover -s tests -v
```

Development used seeds 71000–71099 to smoke-test the implementation; the reported evaluation uses separate seeds 81000–81099 for each of the three scenarios, 100 paired worlds per scenario. The result contains per-world public token attributes, outcomes and paired aggregates: [escape-benchmark.json](../examples/escape-benchmark.json). This is a synthetic held-out seed split, not independent validation or external data.

Each trace labels candidate predictions as `imagined`, and only the executed result as `simulated`; it is a benchmark-specific trace rather than a document conforming to the general experience-v1 schema. An imagined alternative never increments evidence counts. Setting `--weight 0` recovers the feedback-only policy exactly for immediate imagination.

## Results

| Scenario | Metric | Fixed | Feedback-only | Immediate imagination | Horizon imagination |
| --- | --- | ---: | ---: | ---: | ---: |
| Stationary | Solved | 19% | 38% | 84% | 84% |
| | Mean penalized time | 68.10 | 60.41 | 42.90 | 43.53 |
| | Failed attempts | 4.43 | 1.87 | 0.45 | 0.48 |
| Drift | Solved | 3% | 25% | 68% | 65% |
| | Mean penalized time | 70.01 | 62.89 | 45.80 | 46.86 |
| | Failed attempts | 4.82 | 2.07 | 0.91 | 0.99 |
| Noisy | Solved | 16% | 37% | 30% | 30% |
| | Mean penalized time | 68.37 | 61.19 | 63.99 | 64.59 |
| | Failed attempts | 4.29 | 1.87 | 2.42 | 2.75 |

Mean penalized time assigns a failed episode all 71 ticks regardless of when it ran out of feasible actions. Successful-only time, attempt count and mean energy used are also in the JSON; successful-only time is selection-biased if policies solve different episodes.

Against feedback-only, immediate imagination solved 47 worlds uniquely and lost 1 in stationary, won 45 and lost 2 in drift, and won 15 and lost 22 in noisy. These expose a positive inductive bias when the clue is informative and a cost when it is not. The extra horizon policy solved 2 worlds uniquely and lost 2 in stationary, won 2 and lost 5 in drift, and won 5 and lost 5 in noisy. It did not improve aggregate solved fraction in any scenario and slightly worsened mean penalized time throughout. Reasoning about known future access is not enough if estimated future effects are wrong, and this simple two-move ratio can prioritize a poor first move. These are hypotheses about the failure mechanism, not measured causal attribution.


## Research direction: adaptation before crisis

The motivating question is not how to create a crisis, but how to develop the capacity for improvisation before one occurs. A system should be able to observe its environment, imagine possibilities the designer did not enumerate as a solution path, test a choice, and update its beliefs from what actually happens. Disappearing opportunities make acting and learning over time measurable; they do not establish a reason to remove real-world safety constraints.

A stronger next benchmark will hold out entire families of object-role combinations and transition rules, rather than only additional random seeds from the same distribution. It will compare matched policies using the same observation and action-composition primitives, assess whether novel sequences transfer to unfamiliar worlds, and measure anticipation before opportunities close. This is a proposed experiment, not a result of the present study.

## What this does not establish

No claim of human instinct, AGI, unrestricted invention or actual escape ability. The agent invents bounded compositions of representational primitives, not new physics; the clue is an explicitly engineered inductive bias. A weak fixed policy is a useful baseline but not a strongest possible competitor. Worlds are re-created from known distributions, and the algorithm does not learn across episodes. Time effects are deterministic, phase is visible and future access is known; real-world uncertainty is not represented. Evaluation uses only one held-out seed family per condition and no external data. Future contributors can introduce larger compositions, calibrated reliability estimates, memory transfer, stronger baselines, unknown access dynamics and independent test distributions. Report negative results too.

[Back to the project](../README.md)
