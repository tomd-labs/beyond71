# Cross-family improvisation: evaluation protocol

This is a pre-evaluation internal protocol, not an independently timestamped preregistration. Development used only a three-world smoke test of the familiar family at seeds 90000–90002. Evaluation uses reserved seeds 91000–91099, 100 matched worlds in each of seven families. All policies receive identical objects, costs, public signals, action grammar and budget. Hidden transition rules are not available to the policy. Evaluation compares transferable policy heuristics, not trained model weights.

| Test family | Roles | Hidden pair rule | Signal | Hidden drift |
| --- | --- | --- | --- | --- |
| familiar | A/B/C | sum | informative | no |
| roles | D/E | sum | informative | no |
| transition | A/B/C | bottleneck | informative | no |
| both | D/E | contrast | informative | no |
| misleading | D/E | bottleneck | misleading | no |
| noisy | D/E | contrast | independent | no |
| hidden_change | D/E | contrast | initially informative | at tick 27 |

Role pair interactions also change for unseen role pairs; this is not a simple relabeling. All worlds lose access to T1 at tick 30, a public rule. Each world has 55 time ticks, 10 energy units and objective 12 abstract charge. A single/pair use action adds the hidden transition feedback to charge with floor zero; a probe costs four ticks and one energy and reveals one object's current effect without changing charge. Unused actions are generated compositionally. The simulator never supplies a prescribed success path.

Comparators: static public-clue planner, feedback-only, fixed prior, evidence-sensitive calibrated-rank policy, two-step lookahead with same adaptive reliability, and calibrated no-probe ablation. The planning baseline takes direct action by design; all other policies except the no-probe ablation have the same probe interface. No policy may use knowledge of the hidden family or future effects. Forecasts are not observations.

Primary comparison: solution fraction of calibrated vs feedback-only, paired by seed, separately by family. A negative result in held-out families challenges the transfer hypothesis. Secondary: penalized time (failed episodes assigned 55), actual resource use, failed attempts, recovery count (positive use following nonpositive use), evidence per tick, mean positive-feedback Brier score and positive novel compositions. Pair novelty is a role pair outside the development role-pair set, irrespective of whether its outcome succeeds. Report absolute novel pair count, positive novel pair count, and all paired wins/ties/losses with descriptive 95% paired bootstrap intervals (1000 seeded resamples). These intervals are not multiplicity-adjusted or evidence of real-world generalization.

Outcomes are evaluated once according to this protocol; exploratory variants after evaluation must be labelled separately. This is a bounded synthetic benchmark, not a claim of AGI, unrestricted creativity or independent validation.
