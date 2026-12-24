# Beyond71 research roadmap

Intelligence Through Experience is the research direction, not a claim that the current implementation exhibits human intelligence.

## Milestones

| Stage | Deliverable | Evidence needed |
|---|---|---|
| v0.1 (completed) | Paired contextual decision benchmark, static and experience-adaptive agents | Deterministic synthetic trials, stationary control, tests |
| v0.2 (completed) | Local visual experiment report, context-sensitive benefit/hazard example, versioned JSON substrate | Report command, repeated-context tests, semantic validation and replay |
| v0.3 (proposed) | Change-sensitive memory and stronger baselines | Held-out scenario family; random and tuned-static comparator; report where each wins |
| v0.4 (partial research prototype) | Generate constrained candidate actions and counterfactual hypotheses | [Café experiment](cafe-experiment.md) tests counterfactual ranking with matched menus; [The Last 71 Seconds](escape-experiment.md) tests bounded compositional generation and two-step foresight; independent validation remains proposed |
| v0.5 (proposed) | Independent evidence and temporal calibration | Source provenance, uncertainty calibration, invalidation and contradiction tests; no claims from synthetic evidence alone |
| Future research | Experience-driven, multi-domain contextual adaptation | Independent reproducibility, explicit failure modes, safety constraints, ethically obtained evaluation data |

## Good first issues

These are suggestions for contributors, not existing GitHub issue numbers.

1. **Add a seeded random-policy comparator.** Expose the RNG seed; include paired comparisons using the same simulator as the other agents. A regression test should confirm reproducibility.
2. **Make benchmark scenarios data-driven.** Add a versioned synthetic configuration loader, validate reward ranges and context/action dimensions, and retain a deterministic default fixture.
3. **Add a recency-sensitive alternative policy.** Compare it using held-out seeds and report its stationary regret, not only drift wins.
4. **Test contradiction and stale hypotheses.** Add experience records containing two alternative predictions; verify that replay counts only executed observations and maintains separate evidence partitions.
5. **Report uncertainty calibration.** Explicitly distinguish the heuristic UCB bonus from calibrated predictive uncertainty and propose a bounded, testable calibration experiment.
6. **Strengthen accessible report presentation.** Make keyboard navigation and color-independent chart labels clearer while keeping the report standalone and dependency-free.

## Acceptance criteria

Each new result should include the configuration, code, seed(s), exact entry point, metrics, control/comparator, known limitations, and at least one relevant regression test. Improvements must be reproducible, and null or negative results should remain visible.

Do not collect personal information, experiment on people or physical hazards, or present an unexecuted counterfactual as observed evidence.
