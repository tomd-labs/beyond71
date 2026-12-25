# Experiment Studio

Open index.html directly in a modern browser, or serve the repository's docs directory using any local static server and open /lab/. No dependencies, credentials, network requests, accounts or payments are required. External links lead to the public project only.

Choose a scenario, starting seed, trial count (1–120), decisions per trial (12–200), at least two policies and a comparison baseline. Run and export JSON. Each experiment contains configuration, summary metrics, all per-seed outcomes and first-seed detailed traces. The exact same inputs regenerate the same results.

This independent browser implementation does not reproduce the Python experiments' random streams, scenario mechanics or reported results. It compares a competitive static cue rule, feedback-only UCB-like policy, fixed cue prior, and reliability-weighted heuristic on a contextual utility task. The world generates potential rewards for each action before deciding which to execute, with matched seeds and one observation per decision. Only executed observations update policy memory. The simulated scenario is fictional and unitless, not general intelligence or safety/emergency advice.

Reference check: seed 71, 100 paired trials, 71 decisions; average utility:

| Scenario | Fixed | Feedback | Fixed prior | Adaptive prior |
|---|---:|---:|---:|---:|
| Stationary | .8141 | .8007 | .8119 | .8115 |
| Drift | .5935 | .7281 | .7061 | .7297 |
| Noisy | .4974 | .8007 | .7246 | .7735 |
| Misleading | .2464 | .8007 | .5900 | .7456 |

The competitive static baseline wins in stationary worlds; feedback-only wins when cues are unreliable. Reliability weighting helps relative to fixed prior in misleading/noisy worlds, but does not remove that failure mode. These are deterministic example runs, not independently held-out evidence.

Verify JavaScript: node --test docs/lab/engine.test.js.

The public project remains MIT. The original experiment mark and public studio are part of the open research project; no registered trademark or proprietary right is asserted here. Future private workflow products are only a proposal and must use separately valid rights and terms, without restricting existing MIT rights.
