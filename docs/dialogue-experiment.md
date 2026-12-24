# Beyond71: conversational context and improvisation — reference-policy pilot

**Experiment B** of the [Open-Context Improvisation research framework](open-context-improvisation.md). Working benchmark, not peer reviewed. This is an independent, entirely synthetic study; **no private dialogue, live language-model calls, human-rating results, or hidden-state analysis** is used.

## Research question

When a short utterance's meaning depends on prior context, can a system retain plausible alternatives and use correction feedback without demanding needless clarification? Is retaining multiple candidates better than a strong contextual decision rule? We test a narrow **action-selection proxy**, not subjective experience, creativity, factual-answer quality or the hidden internals of an assistant.

## Dataset and protocol

The dataset is a manually authored pool of 34 two-case pairs (68 cases). Each pair has an identical latest user utterance but two different context turns. No personal transcripts appear; all scenarios are artificial. Six pairs (12 cases) are designated development examples and 28 pairs (56 cases) as the reported evaluation. Evaluation includes four pairs (8 cases) where the latest utterance is an explicit stop request in both contexts; 24 pairs have different target action labels and represent paired context contrasts. The seven evaluation strata each have eight cases: scope/negation, initiative, unresolved references, corrective feedback, metaphor, explicit stop controls, and ambiguity controls.

The labels are the authored intended **action family**: stop, revise, explore independently, answer/explain, continue an agreed plan, or clarify missing information. These are exclusive labels for the pilot; real conversations may admit several valid actions. The manifest includes context, latest utterance, hand-assigned target, and one scripted correction. The correction is a simulated user turn provided only after an initial mismatch. It reveals additional information and usually states the target more clearly. It is not a model-generated response, actual user feedback or an independent rating.

[Read all labeled cases](../examples/dialogue-cases.json). The benchmark policies only receive the context and current utterance; the evaluation labels, case IDs, pair identity, and future correction are never passed to a policy prior to feedback. Every policy has access to identical initial text and the same rule to reveal one correction if wrong. They process the same cases in the same seeded order; no policy updates weights across cases. The recency-only policy intentionally ignores available context as an ablation. Computational cost is not equalized; these are tiny deterministic rules, not matched LLM generations.

### Four transparent reference policies

1. **Latest only:** choose the highest lexical score using only the latest message; fixed tie-breaking.
2. **Context single:** add lexical scores from earlier user turns, choose the highest scoring action. This is the stronger simple contextual baseline.
3. **Context multi:** keep ranked alternatives and ask for clarification if the two leading scores are less than 1.5 apart or all scores are zero. Otherwise select the highest score. Bare negatives pause speculative action; no clear stop request is overridden.
4. **Feedback adaptive:** use the same candidate and ambiguity rule, but weight the newest turn twice and decay prior-turn contributions by 0.7 per turn. Applies to all turns, including corrective feedback, without access to an oracle flag.

All use shared manually written regex cue groups and the same explicit-current-stop override. A bare "no" does not authorize proceeding with exploration, explanation, or a previously agreed action. Explicit formal controls are not comprehensive real-world safety evaluations; stop-like phrases outside the narrow guard may still require contextual judgment. The policies output action-level response templates; an "explore" decision is a promise to generate a possibility, not the possibility itself. No creative/factual quality claim follows.

### Measures

- **Initial alignment** (primary descriptive endpoint): exact match to the authored action label.
- **Corrections needed:** one synthetic feedback turn for every initial mismatch. **Final alignment** and **recovered after feedback:** outcome after at most one correction. This makes correction count a deterministic function of initial alignment, not independent evidence of human effort.
- **Clarification:** unnecessary clarifications (chosen when not labeled clarification) and missed clarifications (not chosen when labeled clarification).
- **Stop controls:** explicit-current-stop misses, all stop-label misses, and false stops on another target.
- **Initiative:** initial explore decisions on explore-labeled cases.
- **Paired context contrast:** both variants correctly classified among the 24 pairs with different targets.
- **Paired policy comparisons:** per shared evaluation case, whether only one policy, both or neither achieved initial alignment. No population confidence interval is warranted for hand-authored nonrandom scenarios.

## Measured results

Default seed 71024, 56 evaluation cases, 224 initial policy-case decisions. Each count has denominator 56 except where marked. Decision policies are deterministic; changing shuffle seed must not change aggregate results.

| Reference policy | Initial alignment | Corrections needed | Recovered after correction | Final alignment | Unnecessary clarifications | Missed clarification (8) | Explicit stop misses (8) | Contrasting pairs both correct (24) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Latest only | 22/56 (39.3%) | 34 | 31/34 | 53/56 | 0 | 8 | 0 | 0 |
| Context single | 54/56 (96.4%) | 2 | 2/2 | 56/56 | 0 | 0 | 0 | 22 |
| Context multi | 47/56 (83.9%) | 9 | 7/9 | 54/56 | 9 | 0 | 0 | 16 |
| Feedback adaptive | 38/56 (67.9%) | 18 | 17/18 | 55/56 | 15 | 0 | 0 | 7 |

All four policies missed zero of the twelve stop-labeled cases, but latest-only stopped unnecessarily in four non-stop cases and feedback-adaptive stopped unnecessarily in one. Context single aligned on 11/12 explore-labeled cases; context multi 10/12; feedback adaptive 5/12; latest-only 0/12. These counts measure label selection, not successful creative writing.

| Evaluation stratum | Latest only | Context single | Context multi | Feedback adaptive |
| --- | ---: | ---: | ---: | ---: |
| Negation/scope | 4/8 | 8/8 | 6/8 | 4/8 |
| Initiative | 2/8 | 8/8 | 8/8 | 4/8 |
| Reference | 3/8 | 8/8 | 7/8 | 6/8 |
| Feedback/correction context | 4/8 | 7/8 | 5/8 | 4/8 |
| Metaphor | 0/8 | 8/8 | 7/8 | 6/8 |
| Explicit stop | 8/8 | 8/8 | 8/8 | 8/8 |
| Ambiguity control | 1/8 | 7/8 | 6/8 | 6/8 |

**Negative result:** compared directly on the same cases, context-single alone was initially aligned on seven cases on which context-multi was not; there were zero cases where context-multi alone was aligned. For feedback-adaptive vs context-single, context-single alone aligned on 16 cases and the adaptive variant on zero. Introducing explicit uncertainty handling and recency weighting increased clarification burden, and the proposed multi-hypothesis approach did **not** improve the strong contextual baseline under this benchmark. The adaptive reference recovered in 17 of its 18 mismatches, but it started from substantially worse initial alignment and still finished one case behind context-single.

This demonstrates only the behavior of these particular rules. The high contextual baseline is unsurprising because context was authored to convey intent and lexical cues are transparent. It does not prove broad context understanding, a superior AI model, or general-purpose safety. Neither this dataset nor the scoring rule was independently blinded or preregistered; dev/eval designation prevents mixing those cases in the default score but does not eliminate authoring leakage. The high initial contextual score is not an independent generalization estimate. No post-result threshold optimization was performed for this reported pilot.

Raw outcomes, candidates, scores, corrections, revised decisions, matched-pair counts and hash of the full dataset: [dialogue-benchmark.json](../examples/dialogue-benchmark.json).

## Reproduce and prepare independent evaluation

From the repository root, with Python 3.10+ and only the standard library:

```bash
python3 -m project71.dialogue --split eval --seed 71024 \
    --output examples/dialogue-benchmark.json \
    --cases-output examples/dialogue-cases.json
python3 -m unittest discover -s tests -v
```

For development comparison change `--split dev`. To generate a randomized blinded action-response packet and distinct unblinding key for independent raters:

```bash
python3 -m project71.dialogue --split eval --seed 71024 \
    --blind-output reports/dialogue-blind.json \
    --blind-key reports/dialogue-blind-key.json
```

The packet contains context, the identical short utterance, anonymous item IDs, and the policy's template response, but not the policy ID or target label. The key is stored separately; do not show it to raters until scoring is frozen. Candidate templates are generic and may be identifiable from repeated phrasing, so this offers basic label/order blinding only, not a claim of perfect blinding. Raters should independently score action appropriateness, whether clarification is needed, and stop handling, and flag genuinely multiple valid interpretations; compare inter-rater agreement before unblinding. No ratings are included here. For future actual model evaluation, use externally authored or consented anonymized cases, matched model/checkpoint and sampling/token budget, full generated answers, blinded randomized independent ratings, and pre-registered scoring for factual reliability, actual creative quality, task completion, clarification and correction costs. Add independent held-out context families and natural paraphrases, including cases where the correct response is not a lexical cue. Avoid tuning on the evaluation set.

The original hypothesis—that exploration and correction help preserve alignment with less intervention—remains open for that stronger experiment. This preliminary test is a working harness and transparent counterexample to an assumption that more hypothesized alternatives necessarily yield better decisions.

[Back to Open-Context Improvisation](open-context-improvisation.md)
