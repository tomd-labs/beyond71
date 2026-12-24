# Cross-family compositional improvisation

Experiment A of [Open-Context Improvisation](open-context-improvisation.md). This study tests whether a fallible imagined prior, paid observations and feedback transfer beyond the symbolic worlds in which the policy was designed. It is a fictional numerical experiment, not real-world crisis guidance or evidence of human-like intelligence.

[Evaluation protocol](transfer-protocol.md) · [Raw, paired results](../examples/transfer-benchmark.json)

The protocol was written before executing reserved evaluation seeds. It is not externally preregistered. The familiar development family uses roles A/B/C with additive pair dynamics. Held-out families change role combinations and their actual hidden interactions, transition rules (bottleneck/contrast), signal reliability or unannounced changes in hidden effects. The algorithm sees only public object features and observed feedback, generates feasible single/pair compositions, and has no known correct path. All policies share 55 ticks, 10 energy, and goal 12 charge; higher-cost probes expose an individual's hidden effect without adding charge. The direct planner and no-probe ablation deliberately forgo probing.

The adaptive heuristic tracks recent absolute prediction errors of a signal-weighted and zero-signal estimate. Its bounded prior weight falls as signal prediction errors worsen. This is not statistically calibrated posterior inference; positive-feedback Brier scores describe the resulting forecasts. Probe scores are heuristic, and only actual simulated outcomes update records. The two-step policy forecasts future accessibility, costs and predicted charge, not hidden effects, and does not accrue imaginary evidence. Its computational cost is higher (quadratic candidate scoring vs linear); resource and observation budgets match, but computation is not matched.

## Reproduce

```bash
python3 -m project71.transfer --seed 91000 --trials 100 --output reports/transfer.json
python3 -m project71.transfer --seed 91000 --trials 1 --family hidden_change --trace --output reports/transfer-trace.json
python3 -m unittest discover -s tests -v
```

## Held-out results

100 paired worlds per condition, seeds 91000–91099. Completion fractions are for the synthetic objective only. The first row is a familiar-family control; the other six are held out at the family level.

| Family | Planner | Feedback-only | Fixed prior | Adaptive prior | Lookahead | No-probe | Adaptive minus feedback (95% descriptive interval) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Familiar | 91% | 73% | 91% | 91% | 90% | 91% | +18 pp [11, 26] |
| Roles | 94% | 85% | 94% | 94% | 93% | 94% | +9 pp [4, 15] |
| Transition | 71% | 49% | 77% | 77% | 73% | 77% | +28 pp [19, 38] |
| Both | 64% | 39% | 49% | 46% | 50% | 47% | +7 pp [−4, 19] |
| Misleading | 6% | 70% | 17% | 42% | 43% | 11% | −28 pp [−38, −18] |
| Noisy | 53% | 44% | 42% | 39% | 50% | 43% | −5 pp [−17, 6] |
| Hidden change | 41% | 45% | 40% | 35% | 46% | 37% | −10 pp [−21, 2] |

The transfer hypothesis is supported conditionally, not universally. New roles or a different single transition family alone did not prevent gains. Simultaneous role/rule novelty weakened the result, and unreliable clues or unannounced dynamics yielded losses. The planner actually beats the adaptive prior in the combined and noisy families. Lookahead recovers some performance in difficult worlds, but does not dominate and incurs extra computation.

### Novelty, costs, and calibration

| Family | Feedback / adaptive penalized time | Feedback / adaptive failed attempts | Feedback / adaptive positive novel pairs | Feedback / adaptive Brier |
| --- | --- | --- | --- | --- |
| Familiar | 41.74 / 28.47 | 0.36 / 0.22 | 0 / 0 | .095 / .033 |
| Roles | 36.31 / 24.54 | 0.31 / 0.14 | 1.50 / 1.71 | .094 / .033 |
| Transition | 46.36 / 32.51 | 0.93 / 0.56 | 0 / 0 | .169 / .076 |
| Both | 48.71 / 48.58 | 0.96 / 1.39 | 1.97 / 2.29 | .161 / .218 |
| Misleading | 40.78 / 48.52 | 0.73 / 2.14 | 1.37 / 1.05 | .146 / .303 |
| Noisy | 48.47 / 49.04 | 0.91 / 1.70 | 1.94 / 2.29 | .160 / .235 |
| Hidden change | 48.24 / 49.48 | 1.01 / 1.83 | 1.95 / 2.29 | .167 / .237 |

Novelty is defined against the six possible unordered development role-pairs, not a new action merely because it was unexecuted in the episode. D/D, D/E and E/E are truly excluded from that development grammar. A positive novel pair means positive simulated feedback, not that it completes the overall task. Higher novel composition counts can coexist with lower completion, as in noisy and hidden-change worlds; novelty itself is not intelligence.

Paid probes improved protection against misleading clues: adaptive prior with probes completed 42% versus 11% without probes, but feedback-only reached 70%. In familiar and role-only controls, probes did not improve aggregate completion against the no-probe ablation. These are empirical controls, not proof of optimal observation/action timing. A separate oracle-optimal observation control would be a useful next experiment.

The raw JSON includes all six policies' per-world charge, time, energy, action counts, probes, failures, positive novel pairs, consecutive-failure recovery counts, evidence per tick and Brier scores. Penalized time assigns 55 ticks to failure. Recovery count is not a normalized recovery rate: a policy with more failures has more opportunities to recover. Brier scores are averaged across each world's executed use actions; action selection differs across policies, so this is a descriptive calibration diagnostic, not a common-action calibration test.

## Limitations

No training across development or evaluation episodes; this is transfer of a fixed heuristic, not learned model parameters. The development grammar and test families are human-designed, and observations reveal individual effects under an idealized probe. The engine still assumes additive attribution when hidden pair rules violate that assumption. Public clues supply engineered information; the signal prior, probe scores and adaptive reliability are heuristic. The hidden-change policy does not detect shifts explicitly and may retain stale evidence. No guarantee every world can be solved; no oracle feasibility check. More robust baselines, explicitly optimal observation/action controls, independent held-out distributions and compute-matched comparisons remain necessary. No real data, unrestricted invention, consciousness or general intelligence is claimed.
