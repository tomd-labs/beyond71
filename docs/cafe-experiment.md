# Synthetic café: does imagination improve exploration?

**Research experiment for [issue #1](https://github.com/tomd-labs/beyond71/issues/1).** The café is entirely fictional. Quantities, costs, demand, contexts, and outcomes are synthetic unitless values; none comes from an actual café. This is a test of contextual learning and counterfactual prioritization, not business advice, biological intuition, or AGI.

## Why this experiment?

A decision to order a larger quantity can improve service during busy demand but create waste when demand is quiet. The outcome depends on circumstances rather than a yes/no rule. A curious policy can use previous observations of demand to imagine the likely benefits and harms of an untried order. It must still test the choice and record what actually happened.

We separate two questions:

1. Does simply giving the existing adaptive decision rule more candidate orders improve performance?
2. With exactly the same enlarged menu, does choosing tests using imagined outcomes improve that same rule?

## Three policies; one action per day

| Policy | Candidate order quantities | Decision rule |
|---|---|---|
| Adaptive, narrow | 6, 14, 26 | Existing Beyond71 sliding-window contextual UCB |
| Adaptive, expanded | 6, 10, 14, 18, 22, 26 | Identical UCB logic, more choices |
| Imagination, expanded | 6, 10, 14, 18, 22, 26 | Same UCB and exploration eligibility, but rank choices with counterfactual forecasts |

Every policy sees exactly the same synthetic context on a given day and receives the same instrumented information after taking its chosen action: underlying demand, served units, excess units, and unmet demand. Complete demand is deliberately observable **after** acting even when demand exceeds the order, which is an idealized instrumentation assumption and may not describe real businesses.

The evaluator generates the entire demand schedule in advance for each seed. The agents see only the current context and feedback from previously executed choices. They cannot observe the hidden demand distribution, future demand, or a regime-shift signal. An invariant of the experiment is **one executed order/day** for every policy.

### Utility and trade-offs

For an order \(q\) and realized synthetic demand \(d\):

```text
served = min(q, d)
waste = max(0, q - d)
unmet = max(0, d - q)
benefit = served / 30
hazard = (waste + 1.5 * unmet) / 45
utility = clip(0.5 + 0.5*benefit - 0.5*hazard, 0, 1)
```

These units are deliberately fictional. The objective and costs are identical for all agents. The evaluation-only regret measure compares each executed action with the best action in the **same expanded menu** for the realized demand; it is a hindsight upper bound, not something any agent can know before ordering.

### What counts as artificial imagination?

For each candidate order, the imagination policy asks: *What would have happened if this quantity had been selected under previous observed demands in this same context?* It calculates a hypothetical outcome using the known accounting formula and recent recorded demands. This estimates expected benefit, hazard, utility, and sample forecast spread without executing additional simulator actions.

The original observed-action UCB rule remains in place. With a forecast, the candidate's prioritization score is:

```text
original_ucb_score + 0.5 * (mean_counterfactual_utility - observed_action_mean_utility)
```

Untested actions still receive priority, as in the original policy. The forecast merely ranks previously untried candidates (and later rankings of tried candidates). When there is no context history, the original score/ranking is retained. Setting `--weight 0` recovers the expanded policy exactly. That ablation is covered by a regression test.

The imagination policy has a structural inductive advantage: access to the known accounting equation as a decision model. The input and action budgets match, but the algorithms intentionally differ in how they exploit feedback. This compares the value of a simple model-assisted method, not free-form creative thinking or learning without an assumed world model. UCB uncertainty is a heuristic bonus, and the forecast spread is a descriptive sample standard deviation—not a calibrated probability interval.

## Held-out configurations and results

The fixed configuration uses 100 seeds, 7100–7199, and 71 synthetic days per trial. We use the original 24-observation memory and UCB coefficient 0.25, plus a predefined forecast weight of 0.5. Smaller 7000-range runs were used only for code checks; no parameter sweep or post-result tuning was performed.

- **Drift:** observable contexts are quiet, regular, and busy. Their hidden conditional means change halfway, from (8, 15, 24) to (19, 10, 26), with demand spread 3.
- **Stationary control:** the pre-change means remain constant.
- **Noisy control:** the context label is uninformative about demand; all means equal 16 with spread 7.

The realized demand is rounded and clipped to 0–30. The two controls expose costs and limitations of both menu size and model-assisted exploration.

| Scenario | Narrow adaptive | Expanded adaptive | Expanded + imagination | Imagination vs. expanded: wins / ties / losses |
|---|---:|---:|---:|---:|
| Drift | 0.67158 | 0.66444 | 0.66706 | 57 / 3 / 40 |
| Stationary | 0.65999 | 0.64735 | 0.64810 | 47 / 3 / 50 |
| Noisy | 0.61015 | 0.62225 | 0.62291 | 48 / 3 / 49 |

Mean paired imagination deltas relative to the **same-size expanded comparator** were +0.00262 (drift), +0.00075 (stationary), and +0.00065 (noisy) on a 0–1 utility scale. These are small descriptive effects, not established statistical significance. The stationary median delta was −0.00031, and noisy median 0.00000; many trials do not improve. Importantly, the **narrower policy remains better on average in both drift and stationary cases** despite the modest imagination gains against the expanded policy. So a bigger menu and counterfactual scoring do not guarantee an improvement over a good existing solution.

The full summary includes mean regret, daily waste, unmet demand, service fraction, first/second-half utility, win/loss/tie counts, and paired delta ranges. You can inspect it in [examples/cafe-benchmark.json](../examples/cafe-benchmark.json).

## Reproduce

From the repository root:

```bash
# All three scenarios; writes full paired per-seed outcomes.
python3 -m project71.cafe --seed 7100 --trials 100 --days 71 --output reports/cafe.json

# Small walkthrough with explicit hypotheses and executed outcomes.
python3 -m project71.cafe --seed 7100 --trials 1 --days 12 --scenario drift --experience-log reports/cafe-experience.json
python3 -m project71.experience reports/cafe-experience.json

# Exact no-imagination ablation.
python3 -m project71.cafe --seed 7100 --trials 10 --scenario drift --weight 0

# Regression tests, including fairness and provenance boundaries.
python3 -m unittest discover -s tests -v
```

The trace uses the existing v1 experience schema. A hypothetical record contains candidate outcomes, uncertainty/spread, and the proposed action, with no observed feedback. Its executed counterpart links the hypothesis, records the observed feedback and synthetic operating metrics, and is the only evidence counted in replay. In the 12-day walkthrough, replay excludes 12 imagined hypotheses and counted 12 executed synthetic records; there are no external observations.

## Limits and next steps

- The task uses a fixed menu and a supplied accounting model; it does not invent new actions.
- Synthetic complete demand is unusually informative; realistic censored-demand feedback and carryover inventory could change results.
- Scenarios are hand-designed, not evidence of real-world performance. Future controls should include additional cost functions, different context/state complexity, model error, and independent scenario families.
- Early results do not establish general improvement. Treat the expanded-policy ablation, negative comparisons, and trial-by-trial outcomes as primary evidence.
- A contributor can propose a new forecast rule, but select it on disjoint development seeds and evaluate against the same-size expanded policy on untouched held-out seeds. Keep the narrow baseline and both controls visible. Record prior predictions and actual outcomes separately. No business or personal data is needed.

A next research goal is to generate genuinely novel **bounded** candidate actions and choose when to test them while preserving this explicit evidence boundary and fair action budget.
