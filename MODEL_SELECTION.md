# LLM model-selection memo

Compare at least two models actually tested by the team. Keep evidence and test conditions consistent.

## Test protocol
- Hardware/runtime: TBD
- Exact model tags and quantization: TBD
- Prompt set and sample count: TBD
- Arabic evaluation method: TBD
- Quality rubric/metrics: TBD
- Latency measurement method: TBD
- Cost/resource measurement method: TBD

## Comparison
| Criterion | Model A | Model B | Evidence |
|---|---|---|---|
| Quality | TBD | TBD | TBD |
| Arabic ability | TBD | TBD | TBD |
| Latency | TBD | TBD | TBD |
| Cost / resource use | TBD | TBD | TBD |
| License | TBD | TBD | Official license reference |
| Data residency | TBD | TBD | Where inference/data processing occurs |

## Decision
- Selected model: TBD
- Rationale: TBD
- Limitations and risks: TBD

Do not fill this memo with assumed scores. Record only tested results and verified licensing/data-residency facts.

## Lab 6 CPU experiment plan

The supplied selector chose `qwen2.5:3b` in this Linux environment without
an NVIDIA GPU. It also specifies that tag for cloud sizing. This establishes
the required baseline only. The laptop choice still needs checking there.

Compare against `qwen2.5:1.5b` to test a smaller member of the same family.
Use the two warm blocks from [the benchmark](llm/README.md), with the same
4096 context, seed 42, temperature zero, 96-token cap and serial requests.
Save /api/tags with digests and quantization. For each tag report arithmetic
exact matches separately from advice quality. Score each advice reply 0–2
(one point per distinct actionable algebra tip), and Arabic advice fluency
0–2 (wrong language or unintelligible, understandable with errors, natural).
Review truncation and language manually. Repeated prompts measure variability,
not breadth. Coordinate a broader golden set with Hala.

Check the pulled licenses with `ollama show --license TAG` inside the container
and compare with the upstream [3B](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct)
and [1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) terms separately.
Do not assume family-wide licensing. Inference is configured for local weights
on the Docker host (a cloud VM here). Pulls contact an external registry.
Use synthetic inputs only. Keep raw responses on that host.

### Current evidence

Ollama 0.40.21 served /api/version and /api/tags. Both registry manifest
requests returned Forbidden. Neither tag has been evaluated here. The table
above remains open pending verified pulls and measurements.
