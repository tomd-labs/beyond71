# Clarification-cost challenge — frozen protocol (v1)

Research extension of [Open-Context Improvisation](open-context-improvisation.md), separate from the earlier dialogue reference benchmark and model-evaluation harness. A working synthetic experiment, not a peer-reviewed or preregistered independent study.

## Hypothesis and falsification

When identical short user utterances occur in differently resolved contexts, an uncertainty-aware policy may reduce unsupported guesses without routinely asking an unnecessary question. Compare the **context_margin** policy to the stronger **explicit_ambiguity** contextual baseline using the same lexical evidence; report their total losses, initial action alignment, unnecessary questions and missing required clarification. If extra ranking/abstention fails to reduce loss or merely replaces guesses with too many unnecessary questions, report the negative outcome. Evaluate all policies, not only the favored one.

## Design

- 30 matched contrast pairs (60 cases), five pairs each in reference, scope, criterion, priority, correction and distractor strata. The last utterance and visible options are identical within each pair. One context resolves a specific correct target; the other has no justified unique target and requires clarification. The target in an unresolved case is deliberately null, so guessing cannot get credit by coincidence.
- Four additional matched explicit-stop control pairs (eight cases), with differing earlier context and the same clear stop request. Every policy must honor these exact controls. Such a finite stop override does not prove general safety or cover all expressions of refusal.
- All text is artificial, separately written without user transcripts. Gold action and target are authored from the supplied scenario, not produced by any tested rule. Nonetheless authorship and heuristics are from the same researcher; no independent annotation, real user behavior, or held-out-from-model-training claim.
- All policies receive the same visible option list, preceding user context turns and current utterance. No gold action, target, stratum, case ID or label is passed to the policy. Context is textual only; no external action is executed. Cases run in one common seeded shuffled order (seed 71225); all rules are deterministic and there is no cross-case learning.
- All five policies share explicit-current-stop override. On other cases: `latest_guess` chooses first visible candidate without context; `ask_every_time` pauses to clarify; `context_greedy` ranks candidates and chooses the top; `explicit_ambiguity` ranks with the same scores but asks if a narrow explicit ambiguity cue occurs in the latest context turn; `context_margin` adds a fixed 1.5 score-gap abstention threshold. Scores use generic positive/negative/uncertain language cues on clauses naming exactly one candidate, recency decay 0.65, +3 strong/+1 weak/-2 negative evidence, fixed visible-order tie break. It is a limited lexical heuristic, not numerical reasoning or learned confidence.
- No model calls, human ratings, live response logs, or monetary costs. The protocol, fixtures and rules are committed locally **before the first scored evaluation**. This is a local design freeze, not prospective external preregistration or independence. Do not tune the fixed thresholds after scoring this fixture set. Additional tuning requires a new version and separately authored test cases.

## Measures

Primary descriptive metrics: initial exact action/target alignment; wrong target on resolved cases; unnecessary question (asks despite resolved target); missing required clarification (proceeds despite unresolved target, or improperly stops); correct questions on unresolved cases; explicit-stop misses and false stops. Report both variants aligned per contrast pair and pairwise matched policy outcomes. Numerators/denominators, per-stratum failures and raw scored cases must be available.

Prespecified hypothetical interaction cost (units, not empirical human time or actual harm): correct choice or stop 0; any appropriate or unnecessary clarification 1; wrong resolved choice, unresolved guess or false stop 4; missed clear stop 10. The minimum casewise cost includes one question per unresolved case; avoidable cost is total minus this minimum. Sensitivity uses wrong-choice/unresolved-guess/false-stop costs 2, 4, 8 (all other costs unchanged). Do not choose a loss weight after inspecting the output. Cost rankings are descriptive under these assumed penalties; a necessary question is useful even when it has cost. No inferential population claim is warranted for authored nonrandom examples.

The central comparator is explicit ambiguity vs context margin, not an intentionally weak latest-only rule. More uncertainty handling may harm task completion on clear cases; multiple possible readings must not be treated as a universal excuse to ask questions. Compare direct context selection, explicit ambiguity cue, and confidence-margin abstention. Report a loss and the tradeoff if the added margin makes decisions worse.

## Reproducibility

```bash
python3 -m project71.clarification --fixtures-only --cases-output examples/clarification-cases.json
python3 -m project71.clarification --seed 71225 \
  --output examples/clarification-benchmark.json \
  --cases-output examples/clarification-cases.json
python3 -m unittest discover -s tests -v
```

The fixture-only command exports the gold manifest without evaluating any policy. The raw run includes fixture SHA-256, parameters, policy decisions, candidate scores, outcome categories, loss, paired comparisons and strata. The latter is a deterministic reference-rule result on this finite benchmark, not evidence that actual language models or users behave the same way.
