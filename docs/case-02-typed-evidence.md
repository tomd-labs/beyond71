# CASE 02 follow-up — typed evidence is not semantic entailment

**Research status:** local deterministic diagnostic of a stricter publication gate, not a general fact-checking benchmark, external replication, live model study, or commercial validation.

## Why revise ProofKit?

The original [CASE 02 report](case-02-value-creation.md), [verifier](../examples/case02/proofkit.py), [negative controls](../examples/case02/negative_controls.py), and [recorded outcomes](../examples/case02/negative-controls.json) are retained unchanged. The original hand-written test had 4 false accepts among 7 deliberately invalid statements: correct numbers in the wrong environment, reversed comparison, unsupported hallucination claims, and an invented unmarked denominator. Its numerical-token gate was useful as a minimal provenance check, not as a claim verifier.

The new contract separates typed factual propositions, source references, and prose. For the comparative results from the [pinned primary transfer report](https://github.com/tomd-labs/beyond71/blob/813d57aa6024378338bf3f1de083a0379f0485ca/docs/transfer-experiment.md), it records condition, policy, comparator, metric, endpoints, delta, direction, units, paired-world count, exact seed range, and synthetic scope. It validates arithmetic and compares every typed field with a cited evidence record; it checks the internally stored verbatim source rows against their transcribed values. An open research question remains a question, not an asserted result.

A valid typed object cannot authorize arbitrary natural-language text. The gate only marks prose SUPPORTED when it matches a deterministic rendering of an evidence-bound object, apart from surrounding whitespace. A contradiction in the structured fields or missing/unknown citation returns REJECTED; a missing claim object or text that differs from the controlled rendering returns UNKNOWN. Only SUPPORTED may be passed through a publication gate. No automated publication occurs in the code. Titles, metadata, cross-claim interactions, and visual content are outside its scope.

## Fixture freeze and protocol

The [30-case diagnostic fixture](https://github.com/tomd-labs/beyond71/blob/9d7e819df553516084f020c5459d4eb16cdb0014/examples/case02/typed-heldout-fixture.json) was committed before executing either verifier against it. Expected labels: 5 SUPPORTED, 19 REJECTED, 6 UNKNOWN. The team that wrote the new gate also authored the cases and knew its intended contract; the test is fresh relative to the original negative controls, but is neither independent, blinded, nor statistically representative. This is a designed stress test of behavior, not an estimate of real-world error probability. The original comparator sees identical prose and citation IDs; the typed gate additionally receives an explicit structured claim. Thus this is a comparison of contracts with different information requirements, not matched semantic model ability.

The test runner extracts the original verifier function and evidence constants unchanged from `proofkit.py`, reconstructs its original source URL and citation map, and avoids invoking its report-writing entry point. No original historical reports are regenerated or overwritten.

## Measured outcomes

| Measure | Legacy numerical-token gate | Typed evidence gate |
|---|---:|---:|
| Expected publishable cases accepted | 5/5 | 5/5 |
| Expected rejected cases accepted | 16/19 | 0/19 |
| Expected abstention cases accepted | 5/6 | 0/6 |
| Binary publication-gate agreement | 9/30 | 30/30 |
| Three-way status agreement | not available | 30/30 |
| Explicit UNKNOWN abstentions | not available | 6 |

The legacy gate accepted 21 of 25 cases expected to be withheld under the new conservative contract; this does **not** mean all 21 claims were factually false. In particular, H24 and H25 are plausible truthful paraphrases that the typed gate deliberately abstains on. The new gate's zero accepts outside its own contract is an observed result on this hand-designed set, not evidence of zero factual errors in the wild. All raw cases, expected labels, decisions, reasons and fixture/source hashes are preserved in [typed diagnostic results](../examples/case02/typed-results.json).

### Example

The pinned transfer study states 100 paired synthetic worlds for each condition, with seeds 91000–91099. In the transition family adaptive prior completion was 77% versus 49% feedback-only (+28 percentage points); the misleading family was 42% versus 70% (−28 percentage points). The new validator ties each result to its condition and named policy and comparator. The figures are percentages of simulated objective completion, not dollars, accuracy on arbitrary tasks or human participants. The primary report identifies the adaptive mechanism as a heuristic, not statistically calibrated posterior inference.

A truthful paraphrase submitted without the typed fields is not certified. Even an exact evidence object accompanied by additional unsupported phrasing is held as UNKNOWN. This is the cost of refusing unconstrained paraphrases rather than falsely presenting a numerical gate as semantic understanding.

## Reproduce

Standard library only, Python 3.10+.

```sh
cd examples/case02
python typed_diagnostic.py --output typed-results-reproduced.json
cd ../..
python -m unittest discover -s tests -v
```

Expected summary: legacy 9/30 gate agreement; typed 30/30 gate agreement and 6 abstentions. The original files and previously published v0.4.0 release/OCI image are unaffected.

- [Typed validator](../examples/case02/proofkit_typed.py)
- [Typed evidence records](../examples/case02/typed-evidence.json)
- [Frozen fixture](../examples/case02/typed-heldout-fixture.json)
- [Runner](../examples/case02/typed_diagnostic.py)
- [Raw outcomes](../examples/case02/typed-results.json)
- [Regression tests](../tests/test_proofkit_typed.py)

## Limits and next experiment

This system does not extract trustworthy claims from free text. It assumes a trusted, correctly transcribed evidence registry; internal agreement with archived spans is not source authentication. The exact rendering is a controlled-language interface rather than an entailment model. It does not understand synonyms, implicatures, causal or counterfactual reasoning, numerical rounding, uncertainty intervals, multi-source disagreements, visual assertions, or contextual ambiguity. A semantically equivalent paraphrase can remain UNKNOWN. The validated object focuses on two rows and one open question; it is not a general-purpose evidence schema or a measure of intelligence. Any arbitrary prose leaving the controlled channel requires qualified review or a separately evaluated semantic inference system.

A subsequent trial should freeze independently authored factual/contradictory/ambiguous examples and use separate human labels for truth, provenance, and publication eligibility. It should measure both error and coverage, include unseen evidence sources, conflict, changes in source revisions, valid paraphrases and unsupported implications, and evaluate whether a semantic parser improves coverage without introducing new false accepts. Until then the conservative contract fails closed and no broader claim is made.

[Research overview](https://tomdlabs.com/research/beyond71/).
