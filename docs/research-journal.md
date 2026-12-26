# Beyond71 Research Journal — from evidence to experiments

**TOMD Labs · 26 December 2026**

[Research home](https://tomdlabs.com/research/beyond71/) · [Public journal](https://tomdlabs.com/blog/) · [Knowledge wiki](https://tomdlabs.com/wiki/) · [Research source library](https://tomdlabs.com/sources/) · [Experiment Studio](https://tomd-labs.github.io/beyond71/lab/)

Beyond71 investigates how decision systems learn through experience, assess imagined alternatives and revise their actions when a previously useful rule fails. The goal is defined; the way is discovered. This journal connects the code and reproducible reports in this repository with accessible research articles on the TOMD Labs website.

The central question is not whether an assistant sounds imaginative. Can it generate useful alternatives, preserve the distinction between hypotheses and observations, notice a misleading cue, and demonstrate what changed under a fair comparison? A negative result is as useful as a positive one when it identifies a precise failure mechanism.

## 1. Read first: The Two Faces of AI Improvisation

**[The Two Faces of AI Improvisation: When AI Agents Fail Under Misleading Cues](https://tomdlabs.com/blog/imagination-and-misleading-cues/)** — extended research journal article (21,304 body words in the verified December 26 edition).

The study's essential reversal is visible in two matched families:

| Synthetic world family | Feedback-only completion | Adaptive-prior completion | Difference |
|---|---:|---:|---:|
| Unfamiliar transition | 49/100 | 77/100 | +28 percentage points |
| Misleading clues | 70/100 | 42/100 | −28 percentage points |

The measurements come from hand-designed reference policies over paired synthetic worlds, not live model outputs. Each condition contains 100 matched worlds. The cross-family benchmark contains seven families (700 matched worlds); pooling them would obscure the direction of the reversal. The adaptive heuristic is not a trained neural model or calibrated probability estimator.

The extended website article explains the full condition-level results, cost of probes, limits of lookahead, source reliability, clarification, provenance checking, and how to construct a falsifiable audit of agent behavior. It includes practical illustrations as distinct from measured outcomes.

**Inspect the evidence:** [transfer experiment](transfer-experiment.md), [frozen evaluation protocol](transfer-protocol.md), [raw paired results](../examples/transfer-benchmark.json), [clue reliability follow-up](reliability-experiment.md), [reliability results](../examples/reliability-benchmark.json).

In the follow-up reliability study, clue quality is manipulated independently of world type. Across 2,000 matched condition runs from two disjoint seed batches, a higher-quality clue is more helpful for the tested adaptive heuristic; misleading clues can be harmful. Near-chance findings are inconclusive, and utility differences are on the synthetic score scale, not completion percentages or financial returns. This is internal replication within the authored generator, not independent laboratory replication.

## 2. A distinct evidence track: measured outputs of two local language models

The repository now contains real offline language-model completions in addition to its earlier deterministic studies. Do **not** confuse these evidence tracks: the transfer benchmark's 49/77 and 70/42 results are not Llama or Qwen outcomes.

| Local exploratory protocol | Strict-valid responses | Matched authored action label, out of all requests |
|---|---:|---:|
| Unconstrained output | 7/96 | 6/96 |
| Structured-output rerun | 96/96 | 60/96 |

Two cached quantized 3B instruction checkpoints, Qwen2.5 and Llama 3.2, answered 48 planned synthetic requests each in both protocols. The structured rerun reused the same 96 request conditions and appended a schema-constraining response-format field. It was frozen before the rerun, after observing the original pilot; it is not a fresh held-out validation. All raw responses were retained without post hoc repair.

The structured intervention improved the observed format-validity rate for these known tasks. It does not prove improved underlying reasoning, universal superiority of adaptive instructions or reliable real-world task execution. The authored action labels are not independent human ratings of natural-language answers. Malformed original responses were not given a retrospective semantic score. No feedback correction stage, independent rater study or remote API-provider comparison was executed.

**Read and reproduce:**

- [Provider-neutral evaluation protocol](dialogue-model-evaluation.md)
- [Original unconstrained offline pilot](dialogue-local-model-pilot.md) and [raw-response manifest](../examples/dialogue-local-pilot/results-summary.json)
- [Structured-output follow-up](dialogue-local-schema-pilot.md) and [matched-request results](../examples/dialogue-local-schema-pilot/results-summary.json)
- [Reference-policy clarification experiment (separate synthetic evidence track)](clarification-experiment.md)

The next decisive test is entirely new, independently authored cases, matched conditions and checkpoint repetitions, with blinded ratings of complete replies and separate evaluation of correction after new evidence.

## 3. Reading paths: adaptation and uncertainty

| Website article | What it examines | Repository evidence or related protocol |
|---|---|---|
| [AI improvisation under distribution shift](https://tomdlabs.com/topics/ai-improvisation/) | Research concept: why formerly helpful assumptions may no longer apply after a change. | [Open-Context Improvisation](open-context-improvisation.md) |
| [How to test an AI agent when the environment changes](https://tomdlabs.com/topics/ai-agent-testing-hidden-changes/) | Test-design guide: compare matched tasks across unfamiliar rules, misleading clues and changed conditions. | [Transfer protocol](transfer-protocol.md) |
| [Can AI be creative without hallucinating?](https://tomdlabs.com/topics/ai-creative-thinking-vs-hallucination/) | Research distinction: generating an untested proposal is different from asserting it as verified evidence. | [Experience schema](../schemas/experience-v1.schema.json) and [example log](../examples/experience-v1.json) |
| [Why does AI sound confident when it is wrong?](https://tomdlabs.com/topics/why-ai-sounds-confident-when-wrong/) | Concept note: fluent output and a plausible hint cannot substitute for evidence in the present context. | [Controlled clue reliability](reliability-experiment.md) |
| [When should an AI ask a clarifying question?](https://tomdlabs.com/topics/ai-clarifying-questions/) | Research question: uncertainty about a target differs from uncertainty about the environment. | [Clarification protocol](clarification-protocol.md) |
| [When Should an AI Agent Ask Before Acting? A Practical Test](https://tomdlabs.com/blog/ai-agent-ask-or-act-test/) | Evaluation guide: when a low-cost observation can resolve an ambiguity and when a user question is material. | [68 synthetic contrast and stop-control cases](../examples/clarification-cases.json), [340 reference-policy decisions](../examples/clarification-benchmark.json) |

The clarification case set includes matched variants: the same recent utterance and options can have different validity depending on context. The reference-policy evidence is distinct from the separately executed 96-request local-model protocols above.

## 4. Reading paths: building reliable agents

These website guides propose evaluation approaches. They are not claims that Beyond71 has implemented or validated each entire production workflow.

| Website article | Practical question | Related repository work |
|---|---|---|
| [How to Evaluate AI Agents: A Practical Reliability Scorecard](https://tomdlabs.com/blog/how-to-evaluate-ai-agents/) | Can we verify outcome, evidence, adaptation and authorization independently rather than using one confidence score? | [Experiment challenge](experiment-challenge.md), [transfer experiment](transfer-experiment.md) |
| [AI Agent Memory vs Context Window: Why Agents Forget](https://tomdlabs.com/blog/ai-agent-memory-vs-context-window/) | What should an agent retain to resume a task without treating its own speculation as past experience? | [Versioned experience schema](../schemas/experience-v1.schema.json) |
| [AI Agent Permissions: Why AI Asks Before Taking Action](https://tomdlabs.com/blog/ai-agent-permissions-and-approvals/) | How should a system distinguish knowing a fact from being authorized to change the world? | [Clarification cost study](clarification-experiment.md) |
| [What Is Indirect Prompt Injection? AI Agent Security Explained](https://tomdlabs.com/blog/what-is-indirect-prompt-injection-ai-agents/) | Why retrieved documents must remain source data rather than silent changes to task authority. | [Open-Context Improvisation](open-context-improvisation.md); the synthetic cue experiment is not a prompt-injection benchmark. |
| [How to Verify AI Citations: A Practical Evidence Audit](https://tomdlabs.com/blog/how-to-verify-ai-citations/) | Does the cited source actually support the condition, metric, comparison direction and limits of the assertion? | Related lab research; [CASE 02 evidence diagnostics](case-02-value-creation.md) |
| [AI agents vs automation: when should a workflow improvise?](https://tomdlabs.com/topics/agentic-ai-vs-automation/) | Which tasks benefit from a fixed competent baseline, and which justify controlled exploration? | [Early paired benchmark](../examples/benchmark.json), [transfer report](transfer-experiment.md) |

## 5. CASE 02: can agents discover new value?

[CASE 02 — Beyond Money: Can autonomous AI discover new value?](case-02-value-creation.md) turns a fictional question about the invention of money into a narrower, testable research objective: identify an opportunity, produce a useful artifact and accurately represent its evidence.

- First deterministic pilot: **3 supported, 2 contradicted and 1 unverified** claim out of 6 manually specified fictional-market claims.
- ProofKit: **5/5** prepared artifacts passed the narrow numeric-provenance rule; an intentionally fabricated 100% guarantee was rejected.
- Negative controls: **4/7** deliberately invalid claims were falsely accepted by that same checker. The invalid statements included wrong condition attribution, reversed comparisons, unsupported generalization and a fabricated bare integer.

These diagnostics show how a genuine number and citation can still appear in a false proposition. A checker must assess full evidential support rather than string presence. The tests establish neither actual business demand nor revenue, and there is no live autonomous commercial experiment in CASE 02.

**[Can AI Find a Profitable Side Hustle? Validate the Idea First](https://tomdlabs.com/blog/can-ai-find-profitable-side-hustle-business-idea-validation/)** is the related practical guide: it explains how someone might investigate buyer needs, test a small offer, track evidence and estimate costs before investing. Illustrative financial examples are hypothetical, not outcomes achieved by the lab.

**[What Would AI Invent Instead of Money? | The Council](https://tomdlabs.com/blog/the-council-future-of-money/)** is explicitly fictional. It visualizes the philosophical question motivating CASE 02 and should never be used as evidence that agents have created an alternative economy.

Read the [complete CASE 02 report](case-02-value-creation.md) and [inspect or rerun the pilot artifacts](../examples/case02/).

## 6. From open-world stories to measurable research

[Can AI Play GTA VI? From GTA V Benchmarks to Agent Play Mode](https://tomdlabs.com/blog/can-ai-play-gta-vi-open-world-benchmark/) distinguishes published game-related benchmarks from the lab's fictional story. [Beyond71 Project GTA VI: Autonomous Agent Play Mode | Day One](https://tomdlabs.com/blog/what-if-ai-agents-played-gta-vi/) is a dramatized scenario, not evidence that named commercial models actually played GTA VI.

Our executable research here uses controlled abstract environments. A narrative can motivate a new research question, but it cannot establish the answer. The appropriate way to turn a scene into research is to define an objective, permitted observations and actions, matched baselines, hidden-change conditions and verifiable success criteria before testing.

## 7. Reproduce and challenge the work

The repository-root commands below run the deterministic transfer study and the three small CASE 02 programs; no live language-model account or paid API is required.

```bash
python3 -m project71.transfer --seed 91000 --trials 100 --output reports/transfer.json
(cd examples/case02 && python3 audit.py && python3 proofkit.py && python3 negative_controls.py)
python3 -m unittest discover -s tests -v
```

The local-model reports provide separate instructions for rescoring preserved responses without inference. Repeating inference requires an existing pinned checkpoint and the documented local runner. Keep original captured results unchanged. The interactive [Experiment Studio](https://tomd-labs.github.io/beyond71/lab/) uses its own deterministic browser engine: it is a way to explore the idea, not an exact rerun of the published Python results or a model benchmark.

**Open contribution question:** What matched test would make an agent appropriately abandon a useful prior without overreacting to harmless noise? If a proposed intervention reduces errors on misleading clues but harms ordinary tasks, how should the evaluation report that trade-off?

We welcome counterexamples, well-defined test families and reproducible negative findings. Share the objective, comparison policy, source provenance, seed or input manifest, outcome definition, denominator and costs. Separate measured outcomes from interpretations, and do not submit real personal information.

[Contributor guide](../CONTRIBUTING.md) · [Research roadmap](roadmap.md) · [Discuss the experiment](https://github.com/tomd-labs/beyond71/discussions/4) · [TOMD Labs research home](https://tomdlabs.com/)
