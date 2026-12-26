# Ollama cost experiment

Keeping qwen2.5:3b loaded for five minutes reduced total client wait by **25.1%**
and measured process CPU time by **8.1%** in this serial workload. The slowest
request got slower. Keep the model warm during interactive sessions if memory
permits, then allow eviction. No billing reduction was observed directly.

## Measurements

Run started 2026-12-26 09:45:18 UTC according to the cloud machine clock.
Linux AMD EPYC 9V74, Ollama 0.40.21, Q4_K_M, no GPU. The shared host allowed
4 CPUs and 32 GiB. Docker's cgroup driver was none. The strict benchmark
correctly rejected this as a 2-vCPU / 4-GiB run.

| Metric | 3B unload after each | 3B keep 5 min | 1.5B keep 5 min |
|---|---:|---:|---:|
| Requests | 12 | 12 | 12 |
| Input / output tokens | 621 / 588 | 621 / 588 | 621 / 588 |
| Client seconds summed | 119.06 | 89.15 | 40.91 |
| Server load seconds summed | 39.10 | 0.03 | 0.05 |
| p50 / p95 seconds | 9.73 / 17.72 | 6.28 / 18.56 | 3.08 / 8.13 |
| Process CPU seconds | 374.38 | 344.22 | 159.22 |
| Sampled peak RSS MiB | 2474 | 2485 | 1515 |
| Estimated USD/request | 0.000595 | 0.000446 | 0.000205 |
| Estimated USD/1,000 output tokens | 0.012149 | 0.009097 | 0.004174 |

## Reproduction and interpretation

Run [the local measurement commands](llm/README.md) with no competing clients.
To audit the committed [capture](llm/local-results.jsonl) from the project root:

```bash
python3 llm/summarize.py llm/local-results.jsonl --usd-hour 0.216
```

The uploaded AI381 Lab 6 starter COST.md quotes about USD 0.216/hour for its
smaller cloud configuration. Applying this reference rate to measured active
time illustrates sensitivity only. It is neither a quote for this machine nor
a measured Azure bill. Multiply summed seconds by 0.216/3600, then divide by
12 for unit cost or multiply by 1000/588 for cost per thousand output tokens.
Exclude downloads, warmup and idle time. Always-on charges can remain unchanged.

Each block primes disk cache and unloads the model. Warm blocks then issue one
unmeasured warmup. Four fixed prompts repeat three times in order. Retention
also allows prefix caching. Fixed order and shared load can affect timing.
Client timing uses a monotonic clock. Nearest-rank p95 is the maximum here.
Linux /proc CPU ticks include server and runner work. RSS sums sampled every
100 ms plus endpoints can miss peaks or double-count shared pages.

Both 3B blocks scored 6/6 exact arithmetic and truncated all six advice answers.
Two Arabic replies changed wording. See [quality review](MODEL_SELECTION.md).
Repeat the strict benchmark on a cgroup-enabled host before projecting Lab 6
cloud performance. This local study uses concurrency one.
