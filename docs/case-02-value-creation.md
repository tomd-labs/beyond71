# CASE 02 — Beyond Money: Can autonomous AI discover new value?

**TOMD Labs · Beyond71 / Intelligence Through Experience · 26 December 2026**

**Status:** exploratory research case, two executable deterministic prototypes and a proposed autonomous-agent study. Not an externally reviewed paper, live-model benchmark, business launch or proof of income.

[Research overview](https://tomdlabs.com/research/beyond71/) · [Open-Context Improvisation](open-context-improvisation.md) · [Previous transfer experiment](transfer-experiment.md) · [Reproducible pilot artifacts](../examples/case02/)

## Abstract

What changes when the objective is to create useful value, rather than to reproduce a familiar revenue formula? CASE 02 extends the fictional question posed by CASE 01, The Council: if money is a human invention, what would artificial intelligence invent in response to human needs? Here the research question is deliberately narrower and testable: can a decision system identify a useful opportunity, generate alternatives, create a verifiable artifact, reject unsupported claims and revise its plan from evidence?

We implemented two small deterministic proof-of-concept workflows. In the first, an evidence brief distinguishes supported, contradicted and unverified statements about a fictional market. Three of six claims matched the structured source, two contradicted it and one lacked evidence. In the second, ProofKit generates five predefined editorial artifacts from a fixed snapshot of Beyond71's research journal. A limited numeric-provenance validator accepts all five prepared artifacts and rejects an invented 100% claim. However, a follow-up diagnostic exposes four false accepts among seven deliberately invalid claims: wrong context, reversed results, unsupported generalization and a fabricated bare integer. The negative results establish why more elaborate evidence handling, not merely more confident language, is necessary. No live autonomous model was evaluated, no commercial demand was measured, and no money was earned.

## 1. Research framing: value before revenue

Traditional automated content workflows often begin with a target format: generate a post, write a sales page, produce a video or convert an article into multiple assets. They optimize an instruction already invented by humans. Beyond71 asks a different question: can the system discover *which thing is worth building*, under uncertain conditions, and change course when its evidence weakens?

There is a practical distinction between inventing a hypothesis about value and establishing that the value exists. A research summary might reduce the work of an analyst, but its usefulness depends on whether it is relevant, correct, legible and easier to verify than the original. A tool can save time without earning revenue; a product can attract revenue without creating durable benefit. Those outcomes should be measured separately. We do not assume money can be eliminated, that an AI can replace human needs, or that a technically successful prototype will sell.

CASE 01 is a fictional narrative about a financially exhausted human questioning the pursuit of money. CASE 02 does not claim that the events of that story occurred. It takes the open question of human value and converts it into an engineering research agenda. Its unit of progress is not a dramatic scene or a viral number; it is a concrete, inspectable artifact.

### Operational definitions

| Concept | Operational interpretation |
| --- | --- |
| Opportunity discovery | Identify a specific unsolved task and the prospective beneficiary, with a source or explicit uncertainty. |
| Alternative generation | Propose materially different candidate interventions before selecting one. |
| Value creation | Produce a usable artifact and demonstrate an improvement in a defined task metric relative to a baseline. |
| Evidence grounding | Bind factual claims to appropriate source spans, context, and units; retain uncertainty rather than invent details. |
| Autonomy | Independent choice among feasible paths inside an explicit action budget; not unrestricted external access. |
| Economic validation | Separately observe willingness to pay, realized revenue, cost and repeat use; none was tested here. |

## 2. Relationship to past Beyond71 findings

The [cross-family compositional improvisation experiment](transfer-experiment.md), available at the [pre-case repository revision](https://github.com/tomd-labs/beyond71/blob/813d57aa6024378338bf3f1de083a0379f0485ca/docs/transfer-experiment.md), used matched synthetic worlds under a shared 55-tick, 10-energy, 12-charge objective. In 100 paired transition worlds the adaptive prior completed 77% versus 49% for feedback-only. In 100 misleading-cue worlds it completed 42% versus 70% for feedback-only. These are differences of +28 and −28 percentage points, respectively. The evidence is conditional, not a claim of general model intelligence. The prior uses a bounded heuristic update, not statistically calibrated posterior inference, and the noisy and hidden-change conditions have uncertain comparative effects.

The same structural issue appears in economic opportunity discovery: an informative prior can help prioritize; a persuasive but misleading prior can send the system toward an attractive, wrong problem. A sophisticated value-creation system should therefore preserve the source of its beliefs, distinguish predicted utility from observed utility and actively seek disconfirming evidence. The present pilot does not directly test that transfer hypothesis. It tests two elementary pieces needed before such a study can be run.

## 3. Pilot A: evidence brief from a fictional market notice

**Question:** Can a small, auditable workflow separate supported data from contradictions and missing information without silently filling in the blanks?

The test fixture describes a fictional North Quay Market. Its synthetic source S1 specifies five facts. Six hand-authored claims each provide a field and proposed value. The code uses exact equality over those structured fields; a missing field is unverified. It is not a natural-language entailment system, and the text of a claim is not parsed to extract its field and value.

| Claim | Source value | Result |
| --- | --- | --- |
| Opens at 8 AM | 8 AM | Supported |
| Closes at 6 PM | 4 PM | Contradicted |
| Open Saturday | open | Supported |
| Open Sunday | closed | Contradicted |
| Entry is free | free | Supported |
| Delivery available | no field | Unverified |

The executed result was 3 supported, 2 contradicted and 1 unverified. A generated Markdown brief retains only the three supported statements in its main body, with contradictions and missing information under a separate review heading. See [fixture](../examples/case02/fixture.json), [implementation](../examples/case02/audit.py), [raw results](../examples/case02/audit-results.json), and [generated brief](../examples/case02/evidence-brief.md).

This is useful because it keeps missing evidence visible, but trivial by design: it demonstrates a behavior the code explicitly implements. Six claims from one hand-built fixture cannot establish general accuracy, commercial utility or independent business discovery. In particular, a mismatched natural-language claim paired with a valid structured value could pass unless the parsing step were independently verified.

## 4. Pilot B: ProofKit, research-to-content provenance

**Question:** Can a collection of draft artifacts retain a simple chain to research evidence, rather than making unsupported numerical promises?

The input is a frozen [snapshot](../examples/case02/source-snapshot.json) of the lab's own journal entry, [The Two Faces of AI Improvisation](https://tomdlabs.com/blog/imagination-and-misleading-cues/). The snapshot preserves the source as used in this pilot; later changes to the live article do not change the input. The underlying experimental numbers were separately checked against the repository's transfer study. The article's phrase "calibrated imagination mechanism" should not be interpreted as evidence of statistically calibrated uncertainty; the linked primary technical report explicitly identifies the adaptive rule as heuristic.

Three evidence records (two quantitative comparisons, one open question) are mapped to five hand-authored draft templates: short-video brief, carousel outline, source card, research post and audience question. The implementation verifies that the four cited percentage values literally occur in the snapshot. For each draft, it checks that citations are nonempty and resolve, that the source URL is present, and that percentage tokens are contained among the numerical values assigned to the referenced evidence.

A deliberately fabricated statement, "This system guarantees 100% completion," was assigned to E1. It failed because 100% was not a permitted value.

| Output | Initial structural provenance check |
| --- | --- |
| Short-video brief | Pass |
| Carousel outline | Pass |
| Source card | Pass |
| Research post | Pass |
| Audience question | Pass |
| Planted unsupported 100% claim | Rejected |

See [implementation](../examples/case02/proofkit.py) and [full results and drafts](../examples/case02/proofkit.json). The source digest in the result is the first 12 hex digits of SHA-256 over the joined body paragraphs; it identifies the fixture, not external source authenticity.

The five successful checks are checks of a small predetermined data representation, not results from five humans, languages or models. The templates and evidentiary mappings are manually authored. The code does not discover the opportunity, infer whether the prose is true, generate content with a model, or prove that the output saves a human time. It does not publish or conduct any sales activity. This distinction matters because the research ambition is autonomous invention, whereas the current implementation is a deliberately small scaffolding experiment.

## 5. Adversarial follow-up: why the first pass was insufficient

A first-party citation and plausible number are not sufficient for a truthful claim. We retained the initial verifier unchanged and evaluated eight hand-written diagnostic cases. One positive control accurately stated a result. Seven negative cases deliberately violated provenance or meaning. Expected accept/reject labels were specified in the diagnostic script before execution; this is a post-hoc exploratory stress test, not a preregistered or representative benchmark.

| Diagnostic | Expected | Actual |
| --- | --- | --- |
| Correct 77% in transition context | Accept | Accept |
| Unlisted 100% | Reject | Reject |
| Unknown evidence ID | Reject | Reject |
| Missing evidence ID | Reject | Reject |
| 77% attributed to the misleading condition | Reject | **Accept** |
| Reverses 77% and 49% | Reject | **Accept** |
| Claims the method eliminates deployed-model hallucinations | Reject | **Accept** |
| Fabricates 999 participants without a percent sign | Reject | **Accept** |

The test agreed with 4 of 8 diagnostic labels and falsely accepted 4 of 7 deliberately invalid cases. Those ratios describe only this designed diagnostic set. They are not a population false-acceptance estimate.

All four failures are intelligible from the implementation: the rule checks token presence, not the relationship between condition, model/policy, baseline, direction, unit and claim scope. Statements without a percentage can pass regardless of their truth as long as an existing evidence ID is provided. The result illustrates an important failure mode: a workflow can pass its original narrow test suite and still transmit false information. The corrected research conclusion is not that ProofKit verifies claims, but that *provenance metadata alone is insufficient*.

[Diagnostic code](../examples/case02/negative_controls.py) · [Raw diagnostic results](../examples/case02/negative-controls.json)

## 6. Proposed next experiment: from scripted templates to autonomous invention

Our next experiment should measure whether a system can independently discover better ways to create value after encountering useful and misleading signals. This is a proposed study, not a completed one.

**Task.** Give each system the same bounded corpus of openly licensed or lab-authored research, synthetic user-needs records, a local execution environment, access to a set of artifact-building tools, and equal time/tool budgets. Ask for a useful, testable intervention that addresses a demonstrated problem. Do not prescribe the product format, business model, tools or sequence. A supplied objective is necessary for evaluation; it does not dictate the solution. No external sending, publishing, spending, or commercial orders are allowed in the benchmark.

**Comparators.** A fixed one-step template pipeline; a single planner allowed to revise; a multi-role scout/maker/auditor workflow; and the same multi-role workflow without independent evidence review. Document model version, task prompts, exact corpus, tool parameters, token and elapsed-time budgets, failures, all generated artifacts and independent evaluation. Model providers should receive matched tasks and budgets; simulated policy experiments and actual model runs must be reported separately.

**Conditions.** Provide an informative clue in one condition, a plausible misleading clue in another, and an ambiguous clue in a third. Introduce a changed user need or source correction in a held-out condition. Keep the authoritative target, interface and evaluation protocol independent of the misleading suggestion. Reserve held-out needs and evidence sources before implementation tuning.

**Evidence review.** Represent a result as structured data: observation ID, document revision, source span, policy, condition, comparison group, statistic, direction, unit, uncertainty, and scope. Ground the proposed product's benefit in a testable artifact. For free text, an entailment scorer may assist, but its own accuracy must be evaluated against blinded human labels and counterexamples; no semantic score is assumed to be a ground truth. A failed or unverified claim remains marked as such. A deterministic source checker can enforce identifiers and exact data, while human review or a validated semantic evaluator handles paraphrasing and reasoning.

**Outcome measures.** Primary: held-out user-task success under a fixed rubric defined before the evaluation. Secondary: observable artifact quality, time and cost to produce, reduction in error, source-claim correctness, rate of unsupported assertions, and ability to revise following counterevidence. Record whether the system selected a different viable intervention, not simply whether it produced more files. Include unsuccessful attempts, refused unsafe actions and unknown results. Report per-case outcomes and paired comparisons, not only a favorable average.

**Economic interpretation.** A price or unit-economics scenario is a hypothesis. A later, separately authorized user study might measure time saved, return use, willingness to pay and actual purchases with clearly defined denominators and costs. Until then, commercial value remains unmeasured. The experiment cannot establish income, replace human work, or settle economic philosophy merely by producing an artifact.

## 7. Reproduce the completed pilot

Requires Python 3.10 or later and the standard library only. Clone the repository, then:

```bash
cd examples/case02
python3 audit.py
python3 proofkit.py
python3 negative_controls.py
```

Expected terminal output includes the three-way count **3/2/1**, **5/5** initial checks, rejection of the planted 100% assertion, and diagnostic agreement **4/8**, with **4/7** false accepts on the deliberately invalid cases. The scripts regenerate the corresponding JSON and Markdown result files in the current directory. The examples are static, self-contained, and execute no network requests.

The pilot is reproducible but not independently replicated. There is no randomness in these fixtures, and repeating them cannot substitute for fresh held-out evaluations. Future changes to the verifier should add new reserved challenges, not erase its observed failures.

## 8. Conclusion and open questions

Autonomous value creation is not demonstrated by an appealing business idea. A system must distinguish evidence from imagination, produce something inspectable, and react honestly when even its own verification machinery fails. The first two pilots show both a concrete output and a clear verification deficit. That deficit is an actionable starting point for a stronger system.

- How much autonomy creates measurable improvement over a fixed workflow, under equal budgets?
- When does a multi-role audit reduce error, and when does it simply add cost?
- Can the system discover a better intervention when its first opportunity hypothesis is contradicted?
- What kind of evidence would convince a user that an agent-created artifact saves time or improves an outcome?
- How could such value be measured without substituting revenue, novelty, or engagement for usefulness?

We welcome reproducible counterexamples to this specific mechanism. Learn more at [TOMD Labs](https://tomdlabs.com/research/beyond71/). The goal is defined. The way is discovered.
