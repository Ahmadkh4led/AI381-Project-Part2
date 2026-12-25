# FinOps cost report

This report must contain **measured** results from the team's actual environment. Do not invent prices, performance numbers or savings.

## Baseline
- Hardware / runtime environment: TBD
- LLM and model tag: TBD
- Measurement date and duration: TBD
- Workload (requests, input/output tokens): TBD
- Measurement method and assumptions: TBD

## Unit costs
| Metric | Baseline measurement | Optimized measurement | Method |
|---|---:|---:|---|
| Cost per request | TBD | TBD | TBD |
| Cost per 1,000 output tokens | TBD | TBD | TBD |
| Latency (p50 / p95) | TBD | TBD | TBD |
| Peak memory / CPU | TBD | TBD | TBD |

## Optimization experiment
- Optimization selected: TBD
- Hypothesis: TBD
- Controlled workload: TBD
- Before measurement: TBD
- After measurement: TBD
- Quality impact: TBD
- Conclusion and limitations: TBD

Attach commands, logs, spreadsheets or scripts that make the measurements reproducible.

## Reproduction protocol for Lab 6 CPU sizing

Follow [llm/README.md](llm/README.md). For the same 3B model compare unloading
after each request (keep_alive=0) with a five-minute keep-alive after one warmup.
Each block repeats four synthetic prompts three times in fixed order. Check that
load_duration drops and compare answers and done_reason before claiming a gain.
The 1.5B warm block is a separate model comparison.

Use --usd-hour with a dated, documented combined hourly rate for 2 vCPU and
4 GiB. Without a verified rate the script omits dollar estimates. Active cost
is summed client request seconds times hourly rate divided by 3600. Divide by
request count or multiply by 1000 and divide by summed eval_count. This excludes
downloads, warmup, idle residency and billing granularity. For an always-on
allocation, faster responses alone do not reduce the bill.

Record median and nearest-rank p95 with sample size. CPU seconds use container
cgroup deltas including measurement overhead. max_post_bytes is the largest
post-request sample including cache, not peak RSS. Collect separate peak data
for the final report. Do not extrapolate to concurrent production traffic.

### Cloud preflight

Docker reported cgroup driver none. Compose requested 2 CPUs and 4 GiB, but
inside the container cpu.max was 400000 100000 and memory.max was 34359738368.
The benchmark rejected these shared counters. Run on a Linux Docker host with
delegated cgroup v2 limits before reporting costs. No measured savings yet.
