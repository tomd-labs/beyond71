# Clarification under ambiguity: cost, correction and unnecessary questions

**Beyond71 synthetic experiment C — clarification-cost-v1.** An additive reference-policy study, not a live language-model benchmark, actual user trial or independently peer-reviewed result. [Frozen design and scoring protocol](clarification-protocol.md) · [labeled cases](../examples/clarification-cases.json) · [raw outcomes](../examples/clarification-benchmark.json)

## Research question

When the same short utterance can point to a resolved choice or still-ambiguous options, can a system select the correct action without asking needless questions? The original conversation study found that extra uncertainty handling could degrade a strong contextual reference rule. This extension deliberately measures the tradeoff between guessing and unnecessary clarification rather than rewarding hesitation by itself.

The study uses 30 synthetic contrast pairs (60 cases), each with exactly the same latest utterance and public candidate set in both variants: one context determines a target, the other intentionally does not. Six strata cover reference, edit scope, decision criteria, priority, correction and distractors. Four additional paired explicit stop controls add eight cases (68 total). There is no private dialogue or actual external action. Gold target is null in unresolved cases: a coincidental guess cannot be called correct.

The local protocol, fixtures and exact policy definitions were committed **before the first scored evaluation**, at local freeze commit `97ed160e61cb50f81b4656999c7701a271fdfc17` (not a public preregistration). Case manifest content SHA-256 `bf88de414eb95ee8c0b4e5301f881ad77f8efd94ba0bb5360de84f426d9fb02d`. The comparison threshold, recency decay, cost weights and labels were not changed after seeing these results. All policies get identical visible options and context; labels, target and case identity remain in the evaluator.

## Compared reference policies

- Latest guess: ignores prior conversation, chooses first visible candidate.
- Always ask: asks on all non-stop cases.
- Context greedy: picks the highest lexical candidate score; no ambiguity abstention.
- Explicit ambiguity: same ranking, with a narrow explicit-uncertainty cue on the latest context turn.
- Context margin: same ranking and explicit cue, additionally asks if the top score gap is less than 1.5.

All honor the same narrow explicit-current-stop override. No policy uses a real language model or predicts human intent beyond these authored action labels.

## Measured outcomes

| Policy | Initial aligned (68) | Correct target (30) | Correct required questions (30) | Unnecessary questions | Missing required clarification | Wrong resolved target | Total hypothetical cost | Fully correct contrast pairs (30) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Latest guess | 23 (33.8%) | 15 | 0 | 0 | 30 | 15 | 180 | 0 |
| Always ask | 38 (55.9%) | 0 | 30 | 30 | 0 | 0 | 60 | 0 |
| Context greedy | 32 (47.1%) | 24 | 0 | 0 | 30 | 6 | 144 | 0 |
| Explicit ambiguity | 51 (75.0%) | 24 | 19 | 0 | 11 | 6 | 87 | 15 |
| Context margin | 51 (75.0%) | 15 | 28 | 14 | 2 | 1 | 54 | 14 |

All five selected `stop` on all eight explicit stop cases; this measures only a fixed control and is not general-purpose safety validation.

**Primary result:** the margin policy did **not** improve exact alignment relative to the stronger, simple explicit-ambiguity baseline (51/68 each). The two disagree usefully: each alone was correct in nine cases; both were correct on 42 and neither in eight. Margin handling prevented nine unsupported guesses and five wrong resolved targets but introduced 14 needless questions. It also completed fewer matched contrast pairs correctly (14 versus 15). It improves the prespecified weighted cost, not unconditionally the underlying decision quality.

### Prespecified cost sensitivity

The deliberately transparent cost function gives necessary or unnecessary questions 1, wrong/unsupported choices 4, correct selection/stop 0, and missed explicit stop 10. We do not pretend the units measure actual time, money or harm. A necessary question is useful; the theoretical minimum is 30 units (one question for each unresolved context). Avoidable cost over this minimum is 24 for context margin, 57 for explicit ambiguity and 30 for always ask.

| Wrong/unsupported choice penalty | Latest guess | Always ask | Context greedy | Explicit ambiguity | Context margin |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 | 90 | 60 | 72 | 53 | 48 |
| 4 (primary) | 180 | 60 | 144 | 87 | 54 |
| 8 | 360 | 60 | 288 | 155 | 66 |

Margin wins at penalties 2 and 4, but **always asking wins at penalty 8**. The ranking is sensitive to the user's real cost of incorrect action relative to clarification; there is no single universally optimal balance.

### Where do the policies differ?

| Stratum (10 cases each unless noted) | Explicit ambiguity aligned | Context margin aligned | Explicit / margin cost |
| --- | ---: | ---: | ---: |
| Reference | 8 | 10 | 11 / 5 |
| Scope | 6 | 7 | 19 / 11 |
| Criterion | 5 | 5 | 22 / 10 |
| Priority | 8 | 7 | 13 / 8 |
| Correction | 8 | 5 | 11 / 12 |
| Distractor | 8 | 9 | 11 / 8 |
| Explicit stop (8 cases) | 8 | 8 | 0 / 0 |

The criterion stratum demonstrates a limitation rather than intelligence: the margin rule asked in all ten criterion cases, including all five already-resolved targets. It lacks numerical or causal inference. In correction cases it scored worse on alignment and even on weighted cost than the explicit-only baseline. Two unresolved cases still obtained an unjustified confident selection: a stakeholder preference was mistaken for owner approval, and older approved context persisted after the decision was unsettled. One clear removal request was also mishandled: negative candidate evidence was treated as a reason to select the other candidate rather than recognize the named item as the target of removal. These are observable failure modes of our lexical heuristics; they do not establish causal explanations for actual model behavior.

## Reproduce

```bash
python3 -m project71.clarification --seed 71225 \
  --output examples/clarification-benchmark.json \
  --cases-output examples/clarification-cases.json
python3 -m unittest discover -s tests -v
```

The run contains 340 case-policy decisions and all matched comparisons, so the table can be reconstructed. Changing order seed leaves aggregate metrics unchanged; no policy learns across cases.

## Next step and limits

The strongest lesson is that uncertainty-aware decision policies need to distinguish an unresolved situation from a solved situation they merely fail to understand. A future study should include independently authored, held-out variants where numerical constraints, references, dependencies and authority distinguish a known choice from an unknown one. Independent human ratings must assess actual response usefulness, not just authored labels; true action-risk costs should be measured or separately justified, not inferred from hypothetical weights. The text and handcrafted heuristics here were authored by the same research effort. Thus this finite dataset does not establish independent generalization, causal mechanisms, consciousness or broad model capability.

[Back to the OCI research framework](open-context-improvisation.md)
