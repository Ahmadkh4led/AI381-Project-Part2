# LLM model selection

Keep **qwen2.5:3b** for the non-commercial Lab 6 CPU project. The supplied
choose_model.py selected it on this host with no NVIDIA GPU. It is the course's
cloud baseline and gave more natural Arabic in two warm replies. The smaller
model was faster and used less memory. This sample cannot establish general
superiority. Recheck selection on the team's laptop before deployment.

## Warm comparison

Ollama 0.40.21, Linux AMD EPYC 9V74, shared 4 CPU quota and 32 GiB ceiling.
Both models used Q4_K_M, 4096 context, temperature 0, seed 42, a 96-token
limit and five-minute retention. Each answered the same four synthetic prompts
three times serially. [Raw responses and digests](llm/local-results.jsonl)
include a separate unloaded baseline. [Cost calculations](COST.md) use a
hypothetical common rate.

| Warm metric | qwen2.5:3b | qwen2.5:1.5b |
|---|---:|---:|
| Digest prefix | 357c53fb659c | 65ec06548149 |
| English / Arabic arithmetic exact | 3/3 each | 3/3 each |
| English advice points | 3/6 | 6/6 |
| Arabic advice points | 3/6 | 3/6 |
| Arabic fluency points | 5/6 | 3/6 |
| Responses cut short | 6/12 | 6/12 |
| p50 / p95 seconds | 6.28 / 18.56 | 3.08 / 8.13 |
| CPU seconds / sampled peak MiB | 344.22 / 2485 | 159.22 / 1515 |
| Estimated USD/request | 0.000446 | 0.000205 |
| Bundled license | Qwen Research | Apache 2.0 |

Arithmetic used exact digits after normalizing Arabic numerals. Manual review
awarded one point per distinct actionable strategy, up to two. The smaller
model suggested practice and seeking help in English. The larger elaborated
on practice alone. Both supplied only one distinct Arabic strategy before
cutoff. Fluency scores cover the visible Arabic text, with 0 for unintelligible,
1 for understandable with errors and 2 for natural wording. The larger model
repeated a word in its first reply, then produced two clearer openings.
The smaller repeated “الخطية والخطية” each time. All advice hit the length
limit. Test a higher cap or shorter requested format before using for tutoring.
These are single-reviewer judgments on repeated prompts, without a golden set.

## License and privacy

Verified both bundled licenses with the [documented commands](llm/README.md).
The [3B research terms](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct)
restrict this use to non-commercial research/evaluation. Obtain appropriate
rights before commercial use. The [1.5B Apache 2.0 terms](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct)
require preserving relevant notices on redistribution. Both ran inside the
local Docker service on a cloud VM with cloud inference disabled. Pulls contact
external servers. Only synthetic examples are published. No student records,
laptop, cluster, Agent tool calls or region-specific compliance were tested.

## Follow-up on incomplete advice

The original six warm 3B advice responses all reached 96 tokens. In a separate
[follow-up](llm/advice-results.jsonl), we requested two numbered lines with
one short sentence each and raised the ceiling to 192. All six responses
(three per language) ended with stop and contained two usable suggestions.
They used 24–49 tokens. This tests a combined change on two repeated prompts.
It does not isolate either change or alter the cost baseline. The check lives
in llm/advice.py and does not change the Agent.

## Laptop confirmation

[Windows Docker Desktop evidence](llm/laptop-results.jsonl) under the checked
2-CPU / 4-GiB limits confirms the speed trade-off. Warm 1.5B took 107.60 s
versus 214.54 s for warm 3B over the same 12 serial requests. Median latency
was 9.20 versus 17.19 s. See [laptop costs and memory](COST.md#windows-laptop-replication-with-docker-desktop).

Each of the three blocks passed all six arithmetic checks, including all three
Arabic repetitions. Every advice reply reached the historical 96-token cap
(18 of 18). Arabic advice from 3B covered basics or simplifying equations.
The smaller model repeated linear-equation wording. Neither reliably completed
both Arabic tips. Keep the concise follow-up separate from this benchmark.
Use 3B for the Lab 6 CPU baseline and consider 1.5B for latency-sensitive
experiments. Two repeated questions per language cannot establish broad quality.
