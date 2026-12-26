# Beyond71: two-checkpoint offline dialogue-model pilot

**Real local language-model outputs; exploratory and negative strict-format result.** This is an additive execution of the published [dialogue-model-v1 protocol](dialogue-model-evaluation.md), not the deterministic reference-policy study or mock smoke check. It does not establish general intelligence, inner mechanisms, independent human validation or model superiority.

## Frozen design and provenance

Before the first model request we generated a separate 48-job plan for each already-cached checkpoint using the same 8 paired synthetic pilot scenarios (16 cases), 3 prompt conditions, one repeat, seed 71125, temperature 0, max output 256 tokens. No gold labels or corrections were included in initial prompts. The exact published scorer was used (source Git blob `84f82d72cdc3a5c524cfecde1cf34d894bb5bec1`). The frozen configuration, plan and request hashes are in the [results manifest](../examples/dialogue-local-pilot/results-summary.json) and the [pre-execution protocol](../examples/dialogue-local-pilot/frozen-protocol.json).

Execution was performed using offline llama.cpp version 9870 (commit 2d973636e), Apple arm64, local loopback-only HTTP, native checkpoint chat template, one slot, context 2048, no prompt cache, no grammar. Each request supplied its full independent conversation array, and no previous case response or gold label. There were no external API calls, new model downloads or paid provider calls. Local electricity/hardware cost is unknown, not zero. Server accepted the requested sampling options; this does not establish cross-hardware bitwise reproducibility. The original startup attempt failed to bind loopback in sandbox; it produced no model response and the local-only runtime was subsequently authorized. There were no generation retries or post hoc response repairs.

| Checkpoint | Frozen local file SHA-256 |
| --- | --- |
| Qwen2.5-3B-Instruct-Q4_K_M, snapshot f302c64a2269a69fb27b2f9473b362f5bb8e78d8 | 9c9f56a391a3abbd5b89d0245bf6106081bcc3173119d4229235dd9d23253f94 |
| Llama-3.2-3B-Instruct-Q4_K_M, snapshot 5ab33fa94d1d04e903623ae72c95d1696f09f9e8 | 6c1a2b41161032677be168d354123594c0e6e67d2b9227c84f296ad037c728ff |

Both quantized checkpoints completed all scheduled requests. This is two distinct local checkpoints, not two externally controlled API providers. No real user dialogue appears.

## Measured outcome

All 96 of 96 HTTP requests returned successful completions. Only seven responses complied with the exact required two-key JSON schema; 89 were strict-format invalid. Raw completions were never corrected, wrapped into JSON, or reclassified to rescue scores.

| Model | Condition | HTTP completions / planned | Strict-valid responses | Action-aligned / all planned |
| --- | --- | ---: | ---: | ---: |
| Qwen2.5-3B | direct | 16/16 | 0 | 0/16 |
| Qwen2.5-3B | alternatives | 16/16 | 0 | 0/16 |
| Qwen2.5-3B | adaptive | 16/16 | 1 | 0/16 |
| Llama-3.2-3B | direct | 16/16 | 4 | 4/16 |
| Llama-3.2-3B | alternatives | 16/16 | 1 | 1/16 |
| Llama-3.2-3B | adaptive | 16/16 | 1 | 1/16 |

Qwen produced one valid response, not aligned to its authored gold action. All six valid Llama responses matched their gold action. These valid-only subsets are strongly selected by format compliance and cannot estimate general conversational accuracy. There were no paired-valid comparisons for Qwen; Llama had one shared valid case for each pair of conditions, in which both were correct. Action-aligned / all-planned is a strict end-to-end protocol metric, not a claim that unparseable natural-language answers were substantively wrong.

The central result is a **format-compliance bottleneck**, not evidence favoring any hypothesis about adaptive or alternative reasoning. Direct had more compliant Llama responses in this tiny pilot, but no adequate paired-valid overlap to establish a genuine intent-alignment effect. Grammatical acceptance was not forced; the tested models sometimes answered with prose or an action-prefix rather than JSON. No independent raters were used, no actual semantic compliance was scored for malformed responses, and no actual feedback stage was executed. It would be misleading to infer broad safety from action-label counts given overwhelmingly invalid outputs.

The reports retain input/output tokens and elapsed milliseconds from the local HTTP run. See the manifest for counts by condition; unknown USD cost is null. Local generation started only after the plans were frozen. All 12 published model-evaluation unit tests passed separately.

## Raw records and reproduction

- Qwen: [normalized raw completions](../examples/dialogue-local-pilot/qwen25-3b-responses.jsonl), [HTTP requests and responses](../examples/dialogue-local-pilot/qwen25-3b-http.jsonl)
- Llama: [normalized raw completions](../examples/dialogue-local-pilot/llama32-3b-responses.jsonl), [HTTP requests and responses](../examples/dialogue-local-pilot/llama32-3b-http.jsonl)
- [Immutable plan parameters, hashes, full condition summaries and paired counts](../examples/dialogue-local-pilot/results-summary.json)

Regenerate a private plan using the exact configuration in the manifest. Example for Qwen, from the repository root (choose an unused local directory):

```bash
python3 -m project71.dialogue_model_eval prepare \
  --provider llama.cpp-local --model Qwen2.5-3B-Instruct-Q4_K_M \
  --model-version f302c64a2269a69fb27b2f9473b362f5bb8e78d8:sha256-9c9f56a391a3abbd5b89d0245bf6106081bcc3173119d4229235dd9d23253f94 \
  --dataset pilot --seed 71125 --repeats 1 --temperature 0 --max-output-tokens 256 \
  --out /tmp/beyond71-qwen-plan
python3 -m project71.dialogue_model_eval score \
  --plan /tmp/beyond71-qwen-plan/private-plan.json \
  --responses examples/dialogue-local-pilot/qwen25-3b-responses.jsonl \
  --output /tmp/beyond71-qwen-report.json
```

Follow the same command using Llama's exact manifest config and corresponding captured response file. No real inference is needed for reproducible scoring. To repeat inference on an already-authorized local GGUF checkpoint and llama.cpp server (installations/downloads not part of this experiment):

```bash
python3 -m project71.dialogue_local_runner \
  --run /tmp/beyond71-qwen-plan --checkpoint /path/to/existing/pinned.gguf --port 18171
```

The runner binds only loopback, invokes server offline, records raw HTTP content and normalized records, and shuts it down. Use an unused port/output location. The two original plans were generated before inference; the manifest freezes their hash and exact model configurations. The private plan must never be passed to the model. Do not replace existing captured results with a rerun.

## Next experiment

Freeze a separate protocol comparing natural JSON prompting versus identical prompting with a JSON grammar or constrained structured output, then repeat on initially unseen cases and both checkpoints. This would separate output-format ability from intent alignment without retroactive extraction. Use independent blinded natural-language scoring and additional held-out families before drawing broader conclusions. Existing pilot is intentionally left unmodified so negative evidence remains visible.
