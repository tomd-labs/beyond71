# Controlled clue reliability: when imagination helps or hurts

This study follows [cross-family improvisation](transfer-experiment.md), where clue reliability varied along with other world properties. Here the latent world, action costs, opportunity budget, effects, seed and potential feedback are held identical across reliability levels. Only the clue's probability of identifying the best initial action changes. The experiment is symbolic and synthetic, not real-world safety guidance or evidence of general intelligence.

[Evaluation protocol](reliability-protocol.md) · [Complete paired results](../examples/reliability-benchmark.json)

## Method

Three contexts and four abstract actions; each seed sets underlying net rewards, costs and feedback noise. Every selected policy gets 71 decisions and one observation per decision. A distinct cue RNG produces a shared uniform draw and shared incorrect action per context. If the draw is below the specified reliability p, the clue points to the initial best action; otherwise it names the same incorrect action. At p=.25 the clue is uninformative in expectation (chance with four actions). At p=0 the clue is always wrong. At p=1 it identifies the initially best action, not a hidden future state.

Stationary and midpoint-drift conditions share seed generation, action costs and initial cues; the drift variant rotates underlying benefits at the midpoint. Policies never receive p or latent rewards. The adaptive prior is heuristic: it compares exponentially weighted absolute prediction errors of the fixed prior and neutral estimate, and adjusts the clue weight in [0,3]. Its error history consists only of selected feedback. This is not posterior confidence calibration. The cue-only comparator ignores feedback, and the explicit zero-prior ablation is identical to feedback-only. Nominal regret is evaluator-only.

No tuning on the reported evaluation: a 3-world development smoke run used seeds 93000–93002, while the two evaluation batches use disjoint seeds 94000–94099 and 95000–95099. This is an internal protocol, not independently preregistered.

```bash
python3 -m project71.reliability --trials 100 --steps 71 --output reports/reliability.json
python3 -m project71.reliability --seed 94000 --trials 1 --steps 71 --scenario drift --trace --output reports/reliability-trace.json
python3 -m unittest discover -s tests -v
```

## Results — primary batch, 94000–94099

Mean net utility, 0–1. Each cell uses the same 100 latent worlds for all reliability levels and all comparators. Adaptive delta is measured against feedback-only; brackets are descriptive 95% paired bootstrap intervals.

| Condition | Reliability p | Cue only | Feedback | Fixed prior | Adaptive prior | Adaptive delta (95% interval) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Stationary | 0 | .4380 | .6767 | .6227 | .6530 | −.0236 [−.0273, −.0205] |
| | .25 | .5067 | .6767 | .6429 | .6639 | −.0128 [−.0175, −.0087] |
| | .50 | .5751 | .6767 | .6633 | .6750 | −.0017 [−.0061, .0026] |
| | .75 | .6436 | .6767 | .6845 | .6886 | +.0119 [.0075, .0164] |
| | 1 | .7083 | .6767 | .7051 | .7022 | +.0256 [.0226, .0288] |
| Drift | 0 | .4844 | .6182 | .5786 | .6054 | −.0128 [−.0177, −.0082] |
| | .25 | .5078 | .6182 | .5900 | .6122 | −.0060 [−.0109, −.0011] |
| | .50 | .5342 | .6182 | .6026 | .6189 | +.0007 [−.0047, .0065] |
| | .75 | .5558 | .6182 | .6117 | .6265 | +.0083 [.0030, .0140] |
| | 1 | .5752 | .6182 | .6225 | .6370 | +.0188 [.0135, .0242] |

Realized initial cue correctness: 0%, 23.7%, 49.3%, 74.0%, 100%.

## Results — independent seed replication, 95000–95099

| Condition | Reliability p | Cue only | Feedback | Fixed prior | Adaptive prior | Adaptive delta (95% interval) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Stationary | 0 | .4677 | .6779 | .6218 | .6506 | −.0273 [−.0311, −.0238] |
| | .25 | .5254 | .6779 | .6418 | .6617 | −.0162 [−.0202, −.0120] |
| | .50 | .5886 | .6779 | .6623 | .6746 | −.0033 [−.0078, .0008] |
| | .75 | .6453 | .6779 | .6822 | .6852 | +.0073 [.0027, .0120] |
| | 1 | .7098 | .6779 | .7055 | .7030 | +.0251 [.0223, .0280] |
| Drift | 0 | .5004 | .6235 | .5846 | .6066 | −.0169 [−.0220, −.0121] |
| | .25 | .5182 | .6235 | .5937 | .6117 | −.0118 [−.0172, −.0063] |
| | .50 | .5520 | .6235 | .6077 | .6230 | −.0005 [−.0059, .0047] |
| | .75 | .5687 | .6235 | .6172 | .6306 | +.0071 [.0014, .0125] |
| | 1 | .5876 | .6235 | .6273 | .6403 | +.0167 [.0115, .0218] |

Realized initial cue correctness: 0%, 24.3%, 49.3%, 72.7%, 100%.

## Interpretation and negative evidence

Across both disjoint batches and both scenarios, adaptive imagination is worse than feedback when cues are wrong or at chance. All corresponding descriptive intervals exclude zero. At p=.5, intervals straddle zero in every case; that is inconclusive, not evidence of equivalence. At p=.75 and p=1 all reported adaptive-prior intervals favor improvement in this controlled simulator. These five levels do not establish the exact crossover threshold; further interpolation would be a new exploratory study.

Adaptive weighting mitigates fixed-prior harm in the low-reliability conditions without eliminating it. In perfectly informative stationary worlds, the **simple cue-only policy is best** in both batches; feedback exploration and reweighting impose costs. The adaptive prior also performs worse than a fixed prior there. At perfect initial reliability with drift, adaptation helps after the initial information becomes stale. A more complex policy is therefore not inherently better.

Feedback-only utility and all outcome metrics are exactly invariant across cue levels; the zero-prior ablation matches them. The raw data contains per-seed deltas, wins/ties/losses, utility/regret, phase utility and selected-action prediction error; each interval uses 1,000 deterministic paired-bootstrap resamples. The intervals are descriptive and unadjusted for multiple comparisons. Replication is on distinct seeds of the same synthetic generator, not independent researchers or distribution families.

## Limitations

Strong control comes at the price of a narrow environment: four fixed actions, simple context schedules, known simulator primitives, uniform noise and a single initially preferred action per context. No novel composition is generated here; this experiment isolates clue value independently of compositional transfer. The cue-only positive outcome when p=1 is structurally expected, and actual reliability is unknown to the learners. Action costs reduce net utility rather than determine elapsed time. Simulation feedback is complete and immediate for the chosen action; no outside observations or real data. The adaptive policy uses fixed, human-designed weight heuristics and a 12-observation memory, and prediction-error diagnostics compare different chosen actions. No claim of biological instinct, AGI or unrestricted invention.

Future work: finer reliability sweeps using new evaluation seeds, adversarial cue changes with known true reliability over time, stronger uncertainty-calibrated policies, and delayed or partial feedback. Report controls and negative results, not only the regimes where imagination improves.
