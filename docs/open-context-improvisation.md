# Beyond71: Open-Context Improvisation

**The goal is defined. The way is discovered.**

Research direction proposed by Tomer Dabh / Tom D Labs · 24 December 2026 · Working research note, not a peer-reviewed paper.

**Question:** Can a decision system discover useful possibilities, test imagined alternatives against observations, and adapt to unfamiliar worlds without being given a successful path in advance?

## Abstract

Beyond71 studies the transition from partial perception to possibility, and from possibility to action. We propose *Open-Context Improvisation* (OCI), a working research framework for identifying alternative interpretations, compositional actions, anticipated consequences and feedback under limited resources. The motivating insight is that uncertainty need not automatically produce inaction, nor should imagination replace observed evidence. A system must learn when a hypothesis merits a test, when a prior is misleading, and when commitment is justified.

This note synthesizes a qualitative design discussion and the existing reproducible synthetic benchmark, [The Last 71 Seconds](escape-experiment.md). It proposes two separate evaluation programs: compositional adaptation across new environment families, and conversational adaptation when a human's intended meaning is revealed over time. Neither program establishes consciousness, unrestricted creativity, or general intelligence. **Follow-up pilot status:** [Experiment A: cross-family improvisation](transfer-experiment.md) and [Experiment B: conversational context](dialogue-experiment.md) have been implemented and run as bounded synthetic reference-policy pilots. The stronger independently authored, compute-matched and actual model/human evaluation described below remains proposed. Both pilots report negative results.

## 1. A qualitative case study: interpretation, initiative, and exploration

A private exploratory dialogue inspired the following anonymized observations. They are observations of generated responses, **not evidence of hidden model states, subjective experience, or causal mechanisms**. No personal transcript or intimate details are included.

| Observation | What worked | What failed or remains uncertain | Testable explanation |
| --- | --- | --- | --- |
| An open-ended invitation rather than a predefined question | The system proposed an original fictional setting and extended the imagery. | It sometimes explained the metaphor rather than exploring its implications. | Generating an idea and sustaining exploration may be distinguishable competencies. |
| A change from question-answer interaction to system-led discovery | An open question generated a new direction. | The system shifted initiative back to the human despite a request to continue independently. | Initiative recognition may depend on accurately identifying the conversational goal. |
| A short negative response | Correction was recognized. | The response was read as a terminal rejection rather than a narrower correction. | Recent words may dominate prior context; compare identical words with different contexts and prosody. A clear stop or refusal must still be respected. |
| An ambiguous physical sign: tears may arise from joy, fatigue or other causes | The example demonstrates competing explanations for the same observation. | Mapping the sign directly to one cause can be wrong. | Maintaining competing hypotheses should improve interpretation when additional context arrives. |
| An evolving fictional metaphor | The system generated creative material. | It prematurely assigned a specific intent that the human subsequently corrected. | Premature convergence on one interpretation may reduce relevance and novelty. The transcript cannot establish the underlying mechanism. |
| Repeated qualifications after the nature of a hypothetical was already clear | The distinction between fact and fiction remained explicit. | Repetition interrupted the direction of exploration without adding new information. | Timing and relevance of clarification matter; appropriate caution should be distinguished from needless friction. |
| Corrections and self-review | The system acknowledged corrections and generated alternatives. | Several corrections were required before the inquiry progressed. | Measure recovery time, context retention, user effort and task completion, not only final-answer quality. |

A single dialogue cannot establish a general causal relationship. The next study must use independent examples and blinded evaluation. The goal is not to remove safety constraints, but to investigate how a system can be creative, context-sensitive and truthful simultaneously.

## 2. Inspiration from nature and adaptive behavior

- **Active perception:** a limited field of view is expanded by turning attention or taking a new observation. In a simulation, information-gathering actions can reveal previously unseen affordances. This is an analogy, not a biological claim about human visual fields.
- **Emergence under constraints:** water finding a path around an obstacle or a plant growing toward light illustrates that the outcome can emerge from local conditions without a scripted route. The analogy does not attribute conscious agency to these processes.
- **From uncertainty to action:** distinguish uncertainty resolved by further observation, uncertainty requiring an experiment, and irreversible harm. In a bounded simulator, a low-cost failed probe can be evidence; inactivity also has an opportunity cost. Neither the number of attempts nor risk-taking alone demonstrates intelligence.
- **Adaptation before crisis:** humans and institutions can respond creatively under changing constraints. The project studies adaptation without creating actual crises or presenting fictional survival mechanics as real emergency guidance.
- **Future possibilities:** an agent cannot know the future. It can evaluate alternative trajectories, anticipate opportunities becoming inaccessible, and revise predictions against actual feedback.
- **Continuity:** a versioned experience store can preserve observations, predictions, outcomes, uncertainty, provenance and consent. A prediction is not an observation. This is a functional design proposal, not a claim of persistent consciousness, unlimited memory, or permanent model training from a conversation.

## 3. Proposed OCI loop

1. Observe the currently available state and identify missing information.
2. Maintain plausible alternative interpretations instead of prematurely assigning one label.
3. Generate compositions of available resources and actions.
4. Imagine candidate trajectories and estimate their uncertainty and potential consequences.
5. Account for resource limits, opportunity loss and action cost.
6. Choose an informative probe or a justified action.
7. Record only the actual observed outcome as evidence; keep untested alternatives separate.
8. Update the world model or action ranking when observations contradict predictions.
9. Evaluate transfer in environments or contexts not seen during development.

There is no prescribed successful solution sequence. The simulator still defines observation and action primitives, transition laws, costs and the measurable objective. The research problem is discovery within these constraints, not arbitrary actions or imaginary physics.

## 4. Existing experiment and measured evidence

[The Last 71 Seconds](escape-experiment.md) is a fictional, abstract numerical benchmark inspired by a changing-room scenario. Seven symbolic tokens can be combined into one- or two-token compositions; their hidden effects determine whether the agent accumulates at least 15 units of abstract charge. Policies have 71 ticks and 10 energy units, with two tokens becoming inaccessible at tick 35. All four policies receive matched worlds, observable data and feasible action primitives. There are 100 paired held-out simulation worlds per condition; 300 worlds in total.

| Condition | Fixed rule | Feedback-only | Immediate imagination | Horizon imagination |
| --- | ---: | ---: | ---: | ---: |
| Stationary | 19% | 38% | 84% | 84% |
| Drift | 3% | 25% | 68% | 65% |
| Noisy | 16% | 37% | 30% | 30% |

These are **simulated objective-completion rates**, not human survival rates. The immediate-imagination policy uses a fallible numerical signal as a prior. Relative to the identical feedback-only policy it improved completion in stationary (+46 percentage points) and drift (+43 pp) worlds; it lost 7 pp when signals were uninformative. Two-action lookahead did not improve aggregate completion in any condition and slightly worsened penalized time. It forecasts known future access, not hidden future effects.

The earlier [café study](cafe-experiment.md) found much smaller gains from imagination against an equally sized action menu, and the narrower baseline performed better overall. Both results support asking when imagination helps rather than treating it as intrinsically desirable.

Reproduce the escape study:

```bash
python3 -m project71.escape --seed 81000 --trials 100 --output reports/escape.json
python3 -m unittest discover -s tests -v
```

[Raw data](../examples/escape-benchmark.json) · [Method and limitations](escape-experiment.md)

## 5. Proposed experiment A: cross-family improvisation

[Initial implementation and measured results](transfer-experiment.md).

**Hypothesis:** a policy combining fallible imagination with evidence-sensitive probing and feedback will improve completion and recovery in held-out environmental families compared with a matched feedback-only policy. This hypothesis may fail.

- Separate development and evaluation at the level of object-role combinations, transition-rule families and environmental changes, not merely random seeds.
- Provide the same observation interfaces, action-composition primitives, resource/time budgets and objectives to each policy. Do not encode a successful path.
- Include informative, misleading and uninformative clues, stationary controls, unknown changes, and controls in which immediate action or further observation is optimal.
- Compare a competitive fixed/planning baseline, feedback-only, prior-weighted imagination, uncertainty-calibrated imagination, lookahead, and ablations. Match compute where feasible and report costs otherwise.
- Define novelty relative to combinations and rule families seen in development, not merely new actions within one rollout. Evaluate generalization, successful compositions, failure recovery, completion rate, penalized time, resource use, evidence gained per cost, calibration and negative results.
- Preregister evaluation criteria, seeds, comparison logic and reporting; publish raw paired outcomes, uncertainty intervals and failures. Do not tune on held-out families.
- A failure to improve on feedback-only, or improvements restricted to familiar distributions, would weaken the cross-family hypothesis.

## 6. Proposed experiment B: conversation as a changing context

[Initial reference-policy pilot and evaluation harness](dialogue-experiment.md). The full language-model and human-rating study has not been run.

**Hypothesis:** a system that maintains alternative interpretations and adapts initiative to contextual feedback will require fewer corrections while preserving accuracy and creative value. Evaluate this independently of the numerical simulator.

Construct paired, synthetic dialogue variants with the same short utterance in different meanings, evolving metaphors, explicit role changes, progressively clarified intent and corrections. Include unequivocal refusals, cases where clarification is necessary, and cases where continued exploration is appropriate.

Compare immediate single-interpretation responses, multi-hypothesis contextual responses, and responses incorporating bounded exploration plus correction. Use the same base model, sampling budget, information and task constraints where possible. Randomize conditions and have independent blinded raters assess intent alignment, creativity, task completion, factual reliability, clarification appropriateness, user correction burden and time to recovery. Assess whether the approach produces false positives or excessive uncertainty.

For each response annotate the observable sequence:

`observation → alternative interpretations → response → feedback/correction → revised response → outcome`

This separates the observed behavior from speculative causes. Where a model introduces an unwarranted interpretation, compare alternative hypotheses (missing context, recency, ambiguity, role mismatch) with controlled prompt variants rather than claiming direct knowledge of a hidden classifier.

No private user dialogues are required to perform this proposed evaluation. Use synthetic or explicitly consented anonymized examples, with documented provenance.

## 7. Feedback and open questions

The goal is not only to avoid mistakes but to discover an informative possibility, act on it appropriately, and learn from the result. Measure the actual path to an answer as well as its endpoint. A system should be able to hold context-sensitive interpretations, continue an open inquiry independently, and revise its claims when the evidence changes without sacrificing honesty or appropriate boundaries.

We invite reproducible tests and counterexamples from the AI research and open-source communities, including [@openai](https://github.com/openai). This is an independent research proposal; no affiliation, review, endorsement or collaboration by OpenAI is claimed.

**What if intelligence could learn from possible futures before they happen — without mistaking imagination for evidence?**

Related topics: artificial-intelligence · adaptive-agents · world-models · counterfactual-reasoning · decision-making · uncertainty · ai-research · open-source.

[Back to Beyond71](../README.md)
