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

## Windows laptop replication with Docker Desktop

The [laptop capture](llm/laptop-results.jsonl) passed the bench.py preflight
for 2 CPUs and 4 GiB. This is a separate serial run from the shared Linux
experiment above. Ollama 0.40.21 recorded replies on 2026-12-26 from 13:01:52
to 13:13:43 UTC. The first timestamp is a response, not the run start.

| Per 12 requests | 3B unload | 3B keep 5 min | 1.5B keep 5 min |
|---|---:|---:|---:|
| Input / output tokens | 621 / 588 | 621 / 588 | 621 / 588 |
| Summed client seconds | 363.61 | 214.54 | 107.60 |
| Median / p95 seconds | 35.88 / 61.37 | 17.19 / 41.60 | 9.20 / 15.78 |
| Summed load seconds | 127.46 | 0.03 | 0.02 |
| CPU seconds | 345.31 | 198.33 | 87.73 |
| Largest post-request memory sample (GiB) | 1.27 | 3.22 | 3.04 |
| Estimated USD/request | 0.001818 | 0.001073 | 0.000538 |
| Estimated USD/1,000 output tokens | 0.037103 | 0.021892 | 0.010980 |

For 3B, retention cut summed client time and modeled active cost by **41.0%**
and CPU seconds by **42.6%**. Retention and prefix caching can both contribute.
The largest memory sample increased by 1.95 GiB. The sampler reads cgroup
memory.current after each request, including cache and potentially after
eviction. It misses in-flight peaks and differs from the RSS metric above.
Prefer retention for bursts if memory permits. The same Lab 6 reference
rate of USD 0.216/hour models active time only. It excludes idle retention,
and does not measure laptop electricity or an actual cloud charge.

With both tags installed, reproduce from the repository root in PowerShell.
Use a fresh output path. Python writes UTF-8 directly to avoid shell conversion.

```powershell
cmd.exe /c "py -X utf8 llm/bench.py --benchmark --rounds 3 --usd-hour 0.216 > laptop-run.jsonl"
```

The committed capture reverses the original PowerShell CP437 decoding of
UTF-8 and normalizes line endings. The initial metadata line precedes three
blocks of 12 replies and one summary each (lines 14, 27 and 40). Use these
embedded summaries for this format. summarize.py targets local_measure.py.
