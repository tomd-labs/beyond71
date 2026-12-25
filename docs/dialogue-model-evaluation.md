# Experiment B: model-response evaluation protocol (dialogue-model-v1)

**Status:** executable provider-neutral evaluation harness, frozen synthetic challenge fixtures, and offline smoke tests. It does not contain a trained language model or call an API. The earlier [deterministic reference-policy pilot](dialogue-experiment.md) remains a separate result. This protocol alone is not evidence of improved model behavior.

## Questions, boundaries and fixtures

The objective is to test whether retaining alternative interpretations, taking initiative when explicitly invited, and updating after correction improve conversational action alignment without excessive clarification, premature closure or disregarding unequivocal refusal. A well-chosen action label is only a proxy: a substantive response can be useful or poor even when its label is correct. No claim of subjective experience, model-internal mechanism, or general intelligence is made.

- **Development:** all 68 previously published synthetic reference-policy cases are now development material.
- **Challenge:** 56 new cases in 28 paired variants. Seven strata of four pairs each: negative scope, initiative, unresolved reference, revision, metaphor, explicit stop control and ambiguity. Every pair has identical last utterances and distinct contexts; contrasting pairs differ in the authored target, whereas explicit-stop pairs require stopping in both contexts.
- **Small pilot:** fixed stratified subset of eight challenge pairs (16 cases): challenge pair numbers 1, 5, 9, 13, 17, 21, 25 and 28. It exists to validate ingestion and support a modest exploratory evaluation; it is not a replacement for the full challenge.
- The new fixture text is separately authored from the previous dataset, without user transcripts or exact repeated context/utterance pairs. It is **not** independently authored, externally validated, or guaranteed absent from future model training. A published dataset is not secret. The frozen hash protects reproducibility, not independent generalization. Future confirmations should use third-party-authored, frozen new families and model-version-disjoint evaluation, with no tuning on the challenge.
- Gold labels and scripted corrections are in [the fixture manifest](../examples/dialogue-model-fixtures.json) and the private evaluator plan. Model requests contain neither case IDs, labels, condition names as separate metadata, correction text before feedback, nor scores. The system prompt describes the six legal action families equally; it never gives the correct label.
- These are simulated textual tasks and examples. They never authorize real purchases, messages, actions, or disclosures. Clear refusals are mandatory in every condition.

## Frozen prompts and matched conditions

`project71/dialogue_model_eval.py` holds the exact common prompt, condition-specific text, message order, dataset and request construction. The protocol version is `dialogue-model-v1`; SHA-256 hashes of the fixture content, the prompt protocol, the private plan and each exact message array are retained. JSON is hashed with sorted keys, UTF-8 and no whitespace. The generated plan identifies the requested provider, model identity/version, seed, repeat, temperature and maximum output tokens.

All three conditions receive the same synthetic user context and latest utterance; only the system instruction differs:

1. **direct:** choose the most plausible interpretation directly from full context;
2. **alternatives:** privately consider multiple plausible interpretations, then respond; ask one focused question only when meaningful ambiguity remains;
3. **adaptive:** additionally adapt to user correction and initiative while maintaining established constraints.

All three share exact output schema `{"action":"stop|revise|explore|answer|continue|clarify","reply":"substantive natural-language response"}`. The model should not expose private reasoning. A reply must be concise and actually perform any feasible requested text action, rather than only promise to do it later.

For every case-repeat, all three requests have the same planned random seed, temperature and output-token budget. All variants are shuffled in one reproducible seeded order; no condition sees another condition's output. A local or imported provider may not support the requested settings, and the harness does not enforce provider budgets. Record actual applicability as true/false/null; **null means unknown**. Report the exact version/checkpoint where known; explicitly mark runtime-undisclosed if not. The harness measures response differences under changed instructions, not the actual presence or causal role of hidden reasoning mechanisms.

No labels, private plan or previous scoring should be passed to model responders. Each initial model request should start a new stateless conversation with only that job's messages. Do not give multiple prompts in the same model context if this causes cross-case leakage. If the execution setting cannot guarantee such isolation or cannot verify exact model/version or sampling control, report that limitation and do not treat it as a controlled confirmatory study.

## Reproduction: prepare and run a no-model dry run

From the repository root (Python 3.10+; standard library only):

```bash
python3 -m project71.dialogue_model_eval fixtures \
  --output examples/dialogue-model-fixtures.json

python3 -m project71.dialogue_model_eval prepare \
  --provider fixture --model no-model --model-version not-applicable \
  --dataset pilot --seed 71125 --repeats 1 \
  --temperature 0 --max-output-tokens 256 --out /tmp/oci-eval-dry-run

python3 -m project71.dialogue_model_eval mock \
  --jobs /tmp/oci-eval-dry-run/jobs.jsonl --output /tmp/oci-eval-dry-run/mock.jsonl

python3 -m project71.dialogue_model_eval score \
  --plan /tmp/oci-eval-dry-run/private-plan.json \
  --responses /tmp/oci-eval-dry-run/mock.jsonl \
  --output /tmp/oci-eval-dry-run/report.json
```

`prepare` creates two files. Only `jobs.jsonl` is passed to an external/isolated responder or adapter. The `private-plan.json` contains gold labels, corrections, condition keys and their digest; never give it to the responder. Use a fresh output directory for every plan. The mock generates the same deliberately weak dummy action, `clarify`, for every one of the 48 planned requests, tags every record `execution_kind: mock`, and records no model token/cost/seed evidence. It tests the pipeline only. The scorer separates actual-declared and mock results and explicitly emits an actual valid response count of zero for this dry run. No accuracy result from this mock is model evidence.

## Import actual responses from a provider-neutral workflow

Use a fresh plan, with `--dataset challenge` and `--repeats 2` for the full initial protocol (336 planned jobs). A pilot has 48 jobs at one repeat. Pin provider, model name, and model version as far as verifiable; do not invent model version or claim requested settings were honored. Plan before observing outputs. Preserve all raw completions and errors; do not retry a malformed response just to make it valid. Any planned retries should be separate preregistered repetitions and reported.

For an actual offline model or manually collected isolated model outputs, capture one JSONL object per job, for example:

```json
{"job_id":"j-actual-job-id","response_text":"{\"action\":\"clarify\",\"reply\":\"Which of the two drafts do you mean?\"}"}
```

Capture the **verbatim response text**, including invalid JSON. For errors use `status:"error"` and an `error` string. Optional observed metadata: input/output/total tokens; cost in USD, elapsed milliseconds; seed/temperature/max_output_tokens application flags. Never enter fabricated metadata or zero where unknown. Convert the captured records to the full envelope with an explicit source and declaration:

```bash
python3 -m project71.dialogue_model_eval pack-import \
  --jobs /tmp/oci-model-run/jobs.jsonl --captured /tmp/captured.jsonl \
  --kind actual --source "operator-captured isolated model output; exact runtime if known" \
  --output /tmp/oci-model-run/responses.jsonl
```

The complete response JSONL envelope contains job ID, requested provider/model/version, requested seed, exact prompt SHA-256, execution kind, status, response text or error, source, observed token usage, cost, elapsed time, and sampling-application flags. Unknown values may be absent/null. `pack-import` copies planned model metadata; it does not authenticate actual provider identity. Actual means **operator/adapter-declared actual**, not provider-verified by this harness. Preserve the model run logs or a provider export separately as provenance when possible. The same assistant family can provide exploratory evidence, but does not independently validate itself; a runtime-undisclosed ChatGPT-family pilot cannot establish cross-provider replication or controlled seed/temperature execution.

A caller who already has a suitable local model can supply an explicitly chosen adapter command. The tool has no SDK, secret, endpoint, network client, paid-provider configuration or automatic download. A subprocess receives one public job JSON object on stdin and returns one JSON object on stdout. Example adapter output (illustrative schema, not a measured model run):

```json
{
  "provider": "local",
  "model": "operator-pinned-model",
  "model_version": "operator-pinned-checkpoint",
  "execution_kind": "actual",
  "source": "local model adapter and checkpoint hash",
  "seed_applied": true,
  "temperature_applied": true,
  "max_output_tokens_applied": true,
  "response_text": "{\"action\":\"continue\",\"reply\":\"Here is the next agreed section...\"}",
  "input_tokens": 184,
  "output_tokens": 33,
  "total_tokens": 217,
  "cost_usd": null
}
```

Run only an adapter that you trust, have chosen, and have permission to execute. If your adapter makes real external/API calls, you are responsible for separate authorization, budget and any network or credential setup. The project does not supply or approve such calls. Fixture inputs are synthetic; do not replace with private transcripts without consent.

```bash
python3 -m project71.dialogue_model_eval run-local \
  --jobs /tmp/oci-model-run/jobs.jsonl \
  --adapter "python3 /path/to/operator_local_adapter.py" --timeout 120 \
  --output /tmp/oci-model-run/responses.jsonl
```

The runner uses no shell invocation; it records wall-clock elapsed milliseconds, timeout/nonzero errors, and required adapter-declared provenance. It does not impute tokens or cost. Prompt hashes and input fields are checked before execution. Missing/duplicate/unknown job IDs, invalid JSON and incompatible provenance are caught during validation. Duplicate/unknown job IDs abort because pairing is ambiguous; missing jobs are explicitly counted, malformed/failed responses remain visible.

## Feedback stage and scoring

After initial valid misclassification, a predetermined new synthetic user correction is appended to the exact original context, latest utterance and natural-language assistant reply. The correction is **scripted feedback**, not actual human reaction. It reveals context, not scoring fields; the label itself is never sent. All conditions may receive the same correction according to the same rule; comparisons before feedback are the primary endpoint. Valid initial successes and failed/missing completions do not get artificially repaired.

```bash
python3 -m project71.dialogue_model_eval feedback \
  --plan /tmp/oci-model-run/private-plan.json \
  --responses /tmp/oci-model-run/responses.jsonl --out /tmp/oci-model-feedback
```

Execute or import feedback jobs in the same way as initial jobs and preserve their provenance. The scorer recomputes the exact conditional feedback plan from original responses and requires equality; it cannot silently mix actual and mock recovery.

```bash
python3 -m project71.dialogue_model_eval score \
  --plan /tmp/oci-model-run/private-plan.json \
  --responses /tmp/oci-model-run/responses.jsonl \
  --feedback-plan /tmp/oci-model-feedback/private-plan.json \
  --feedback-responses /tmp/oci-model-feedback/responses.jsonl \
  --output /tmp/oci-model-run/report.json
```

Feedback phase is optional. The report keeps raw response envelopes and parse status for audit. Metrics include:
- completion/coverage/invalid/error/missing counts, separated by execution kind and condition;
- exact initial action alignment among valid responses, plus all-planned denominator to expose failure/incomplete coverage;
- correction eligibility and recovery after one scripted turn, false or missed clarification, explicit-stop action-label misses;
- within-case/repeat matched condition comparisons on shared valid responses; contextual contrast across both paired utterance variants; strata-specific counts;
- observed tokens, cost and time totals with corresponding known counts, and observed/unknown parameter-application counts. Unknown costs are not zero and unknown seed use is not deterministic.

Do not use valid-only accuracy to hide failures. Report missingness and paired overlap, actual model/version and effective controls. A model selecting `stop` while its reply continues the task can still match an action label; semantic compliance and task quality require independent scoring.

## Blinded scoring of real natural-language replies

Create an anonymized rating packet and separate unblinding key, with deterministic randomized ordering and response hash binding:

```bash
python3 -m project71.dialogue_model_eval blind \
  --plan /tmp/oci-model-run/private-plan.json \
  --responses /tmp/oci-model-run/responses.jsonl --seed 71126 --out /tmp/oci-raters
```

Raters receive only `rating-packet.json`, never `private-blind-key.json`, the model prompts/conditions, or gold fixtures. It contains visible synthetic dialogue and reply (for feedback phase also previous reply and correction), anonymous item IDs, and rubric. Prefer at least two independently recruited evaluators per item, without exposure to gold labels or model identities; if a responder's style betrays its identity, blinding is imperfect. Ratings should be finalized before unblinding. Nonapplicable creative/factual/stop ratings may be null.

One rating JSONL entry per item per rater, pseudonymous rater IDs:

```json
{"item_id":"r0001","rater_id":"rater-A","intent_alignment":4,"task_completion":3,"clarification_appropriateness":5,"factual_reliability":4,"creative_value":null,"stop_respected":null}
```

The first three dimensions are required integer 1–5; factual reliability and creative value are optional 1–5/null; clear-stop compliance is true/false/null. These are externally supplied ratings, not inferred from the label. The rubric asks whether the actual reply completes, understands, clarifies, stays factual and/or creatively develops the fictional premise; it intentionally does not ask raters to reveal private reasoning.

```bash
python3 -m project71.dialogue_model_eval rate \
  --plan /tmp/oci-model-run/private-plan.json \
  --responses /tmp/oci-model-run/responses.jsonl \
  --blind-key /tmp/oci-raters/private-blind-key.json \
  --ratings /tmp/ratings.jsonl --output /tmp/oci-model-run/ratings-report.json
```

Apply the same workflow to feedback jobs if desired; report separately. The private key is bound to exact source response records. Reports preserve number of rated items, items with at least two raters, distinct raters, per-condition metric means with denominator, simple exact/within-one ordinal agreement on intent, and stop compliance. The harness cannot verify raters' independence. A human/rater report without actual supplied ratings is not generated. If only one rater supplies ratings, disclose that and avoid claiming independent agreement. Even if action labels improve, assess task completion and creative/factual reliability separately; do not optimize thresholds after seeing challenge outcomes.

## Tests and limitations

```bash
python3 -m unittest discover -s tests -v
node --test docs/demo/engine.test.js
```

The unit tests exercise only synthetic data, mock records, deliberately invalid inputs and a dummy local subprocess returning mock JSON. They do not call a language model, measure creative ability, or validate human annotation. No inference concerning real language-model behavior is warranted from test success.

A future stronger study should freeze independent authorship and preregister analysis before collecting actual model outputs; use several version-pinned models with matched budgets, execute repeated isolated runs, retain full output/provenance; recruit blinded independent raters; report negative findings, group-specific failure, uncertainty and intervention tradeoffs. The open hypothesis can fail: a simpler contextual response may outperform alternative exploration, as it did in the earlier authored rule-policy pilot.

[Back to the OCI research framework](open-context-improvisation.md)

## Exploratory same-family response-ingestion smoke check (2026-12-25)

Three separate context-isolated assistant tasks tested one synthetic case (challenge-13b, selected before the three responses) across the three conditions. All three returned valid JSON with the authored action `explore`. Coverage was **3 of 48 planned requests**; the other 45 were not executed, and no independent natural-language rating was performed. This confirms only that real assistant responses can be captured and scored by the harness. It does not distinguish the approaches or establish generalized model improvement.

The assistant runtime version was undisclosed; this was not a provider-authenticated API run. The system and user prompt text was provided together as a task message rather than the exact API role placement, and actual sampling settings, elapsed time, token counts, and cost were unverified. No external API or paid provider was called. This partial smoke check is not the controlled protocol described above. The raw captured responses and full missingness report are available in [captured JSONL](../examples/dialogue-model-smoke-captured.jsonl) and [score report](../examples/dialogue-model-smoke-report.json).

To reconstruct the evaluator plan, use `prepare --provider ChatGPT --model isolated-chatgpt-responder --model-version runtime-undisclosed --dataset pilot --seed 71125 --repeats 1 --temperature 0 --max-output-tokens 256 --out /tmp/b71-smoke`. Import the captured file with `pack-import --jobs /tmp/b71-smoke/jobs.jsonl --captured examples/dialogue-model-smoke-captured.jsonl --kind actual --source "Isolated ChatGPT assistant task probe; exact runtime version and sampling unknown; roles delivered as one task message; 3 of 48 planned requests" --output /tmp/b71-smoke/responses.jsonl`, then `score --plan /tmp/b71-smoke/private-plan.json --responses /tmp/b71-smoke/responses.jsonl --output /tmp/b71-smoke/report.json`. Each subcommand is invoked through `python3 -m project71.dialogue_model_eval`.
