# Beyond71: structured-output correction in two local language models

**Actual model rerun, no paid APIs.** A separately frozen exploratory intervention following the [unconstrained offline pilot](dialogue-local-model-pilot.md). The original raw evidence and negative format findings remain unchanged. The schema constraint is not evidence of better underlying model reasoning by itself.

## Design and verification

The first run collected 96 real completions from local Qwen2.5-3B-Instruct Q4_K_M and Llama-3.2-3B-Instruct Q4_K_M. Only 7/96 satisfied the exact JSON protocol; 6/96 produced a valid, gold-action-aligned response. We therefore froze a second intervention **before its first model request**, after observing the first run. It is not independent held-out validation. The same exact 48-job plan and checkpoint SHA-256 for each model were reused, with identical synthetic message arrays, planned seed, temperature, token limit, native chat template, local backend, no prompt cache and one slot. Only a schema-constraining request field was appended:

```json
{"type":"json_schema","json_schema":{"name":"beyond71_action_reply","strict":true,"schema":{"type":"object","properties":{"action":{"type":"string","enum":["stop","revise","explore","answer","continue","clarify"]},"reply":{"type":"string","minLength":1}},"required":["action","reply"],"additionalProperties":false}}}
```

This is the literal `response_format` payload accepted by the local llama.cpp 9870 server on all 96 requests. The public raw HTTP records preserve each exact request and completion. The matching test verifies each new request differs from the original exclusively by that field; the server accepted it, and every constrained completion passed the strict parser. The server does not separately echo its internal grammar state, so the evidence concerns accepted parameter, observed structured outputs and matching request records, rather than a claim about hidden decoding internals. No retries, response repairs, hardware purchases, remote API or model downloads occurred.

Frozen schema protocol SHA-256 `c0be190c2e3cbe4fd47893d459746f865490dfdd37e12458d166e33aa2ea3040`. The original plan and request-file hashes match exactly. See [frozen protocol](../examples/dialogue-local-schema-pilot/frozen-schema-protocol.json) and [full results manifest](../examples/dialogue-local-schema-pilot/results-summary.json). The same published dialogue-model-v1 strict parser and scorer were used.

## Results

| Checkpoint | Prompt condition | Original valid / 16 | Structured valid / 16 | Original aligned / 16 | Structured aligned / 16 |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen2.5-3B | direct | 0 | 16 | 0 | 9 |
| Qwen2.5-3B | alternatives | 0 | 16 | 0 | 9 |
| Qwen2.5-3B | adaptive | 1 | 16 | 0 | 11 |
| Llama-3.2-3B | direct | 4 | 16 | 4 | 11 |
| Llama-3.2-3B | alternatives | 1 | 16 | 1 | 10 |
| Llama-3.2-3B | adaptive | 1 | 16 | 1 | 10 |
| **Total** | | **7/96** | **96/96** | **6/96** | **60/96** |

Both structured checkpoints completed every request; no format errors remained in this pilot. All-planned gold-action-aligned outputs rose from 6.25% to 62.5%. This is a strict end-to-end protocol metric, not semantic accuracy of all original prose responses. Valid-only alignment in the original was 6/7 (85.7%), a severely selected small subset dominated by Llama, whereas the new valid-only denominator is all 96. These percentages are not directly comparable as evidence of change in underlying semantic competence.

At the individual matched job level, 54 became aligned, 6 were aligned in both runs, zero lost previously valid aligned status, and 36 remained unaligned. Qwen 29/48 (60.4%) and Llama 31/48 (64.6%) aligned under schema. Combined prompt conditions: direct 20/32, alternatives 19/32, adaptive 21/32. These descriptive counts **do not support a universal adaptive advantage**.

- Qwen adaptive was correct on two cases that direct and alternatives missed; no reversed paired difference (11 vs 9 of 16). Llama direct was correct on one case that adaptive and alternatives missed; no reversed paired difference (11 vs 10 of 16).
- Complete context-contrast coverage is now seven distinct contrasting pairs per condition per model; both variants aligned in Qwen 2/7 direct, 2/7 alternatives and 3/7 adaptive; Llama 4/7 direct, 3/7 alternatives and 3/7 adaptive.
- All 12 explicit stop-control action labels matched. This is only a finite label-based control; semantic stop compliance is not independently rated.
- Incorrect clarifications and missed required clarification persist. The schema controls grammar, not action correctness or factual grounding. No feedback correction stage or independent human rating was executed.
- Client-observed total request time increased from 68.64 to 96.08 seconds on Qwen, and from 102.51 to 109.05 seconds on Llama. These are descriptive elapsed times, not a randomized latency benchmark. No paid provider charges; local energy and hardware cost are unknown.

## Reproduce scoring and inspect raw data

- Qwen: [normalized responses](../examples/dialogue-local-schema-pilot/qwen25-3b-responses.jsonl), [raw HTTP](../examples/dialogue-local-schema-pilot/qwen25-3b-http.jsonl)
- Llama: [normalized responses](../examples/dialogue-local-schema-pilot/llama32-3b-responses.jsonl), [raw HTTP](../examples/dialogue-local-schema-pilot/llama32-3b-http.jsonl)
- [Result manifest, matched counts, hashes, latency and tokens](../examples/dialogue-local-schema-pilot/results-summary.json)

Regenerate original frozen plans as documented in [the original pilot](dialogue-local-model-pilot.md); score with the above schema response files instead of the original files. Same exact plan hashes. To repeat actual local inference, in an unused directory with the original plan and already installed/pinned local model and llama.cpp, copy the committed frozen-schema-protocol.json to the **parent** of the run folder and invoke:

```bash
cp examples/dialogue-local-schema-pilot/frozen-schema-protocol.json /tmp/local-repetition/frozen-schema-protocol.json
python3 -m project71.dialogue_local_schema_runner \
  --run /tmp/local-repetition/qwen25-3b --checkpoint /path/to/verified.gguf --port 18173
```

The command assumes a pre-generated original plan in that run directory. It makes loopback-only requests to an offline local server, preserves unaltered HTTP bodies, and refuses to overwrite original responses. Repeat scoring without models using Python standard library. The additive regression tests verify schema-only request changes, raw-to-normalized reply identity, exact hashes and reproduced metrics.

## What was fixed and what remains

Transport structured-format compliance was fixed in these two local checkpoints for these 96 known conditions. The intervention enables meaningful measurable action-label comparisons but **does not establish superior intent reasoning**, broader generalization or successful real task completion. Next: freeze entirely new independently authored held-out dialogue cases, evaluate separate checkpoints/repeats under the same schema, obtain blinded ratings for complete natural-language responses, and evaluate correction-stage effects. Preserve the original unconstrained failures as evidence, not a discarded run.
