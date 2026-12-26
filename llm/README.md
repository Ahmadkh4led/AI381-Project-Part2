# Ollama CPU development and measurement

Run from the AI381-Project-Part2 root on sally/llm-serving with Docker Compose v2,
Linux cgroup v2 and Python 3.10+. The uploaded Lab 6 selector chose qwen2.5:3b on
the CPU cloud machine. For a read-only laptop check, extract Lab 6
separately and open a terminal in the folder containing choose_model.py
(the starter's llm directory). In Windows PowerShell run:

```powershell
py -B -c "from choose_model import choose; print(choose())"
```

This calls the supplied hardware selector without rewriting llm/.env.
Record mode, model and why. On Windows, a detected NVIDIA GPU with at least
4 GiB selects qwen3:4b-instruct. Otherwise the selector chooses qwen2.5:3b.
The CPU benchmark alone cannot establish the automatic laptop selection.
If the tag differs, coordinate the serving and Agent configuration with the
team and validate that tag before presenting it.

## Why Ollama

Ollama runs the Lab 6 quantized models on CPU without a hosted inference key.
Its native chat endpoint reports token counts and load times for our cost
experiment. Its OpenAI-compatible /v1 interface also let us test Ahmad's
tool-calling client against the same server. The trade-off is local memory
use. Keeping 3B loaded increased the largest laptop post-request sample
from 1.27 to 3.22 GiB while reducing total client wait by 41%.

Compose isolates the Lab 6 2-vCPU, 4-GiB measurement here because this workspace
has no Minikube or Argo CD installation. This is a local test fixture only.
Zeina owns the preferred cluster deployment. No cluster resource shortfall has
been established. Do not use a Compose deployment exception without evidence.

## Start and check

```bash
export OLLAMA_BASE_URL=http://localhost:11434
export OLLAMA_MODEL=qwen2.5:3b
export COMPARE_MODEL=qwen2.5:1.5b
export OLLAMA_TIMEOUT_SECONDS=180
docker compose -f llm/compose.yaml up -d --wait
curl -fsS "$OLLAMA_BASE_URL/api/version"
docker compose -f llm/compose.yaml exec -T ollama ollama pull "$OLLAMA_MODEL"
docker compose -f llm/compose.yaml exec -T ollama ollama pull "$COMPARE_MODEL"
curl -fsS "$OLLAMA_BASE_URL/api/tags"
python3 llm/bench.py
```

The first check tests the server. Confirm both tags before measuring.
The smoke test prints actual JSON and checks answers in English and Arabic.
On failure inspect `docker compose -f llm/compose.yaml logs --tail 40 ollama`.
A registry failure during pull requires outbound HTTPS access. Never commit weights.

## Ahmad's client contract

Use the exported variables above (the Python script reads the process environment).
Within the same Compose network use http://ollama:11434. In Kubernetes use the
Service DNS agreed with Zeina. Loopback only reaches the same host or pod.
Use a 180-second initial timeout for cold CPU calls, then tune from measurements.
Send POST /api/chat with Content-Type application/json. Example from the host:

```bash
curl -fsS --max-time "$OLLAMA_TIMEOUT_SECONDS" "$OLLAMA_BASE_URL/api/chat" \
  -H 'Content-Type: application/json' \
  -d '{"model":"'"$OLLAMA_MODEL"'","messages":[{"role":"user","content":"What is 8 minus 3? Reply with one digit."}],"stream":false,"keep_alive":"5m","options":{"temperature":0,"num_predict":96}}'
```

Read message.content only on HTTP 200 with done=true and role assistant.
Expected shape (illustrative only) `{"message":{"role":"assistant","content":"5"},"done":true}`.
Record prompt_eval_count, eval_count and total_duration (ns) without student data.
Surface errors, timeouts and missing models as unavailable. Keep Part 1 predictions
in the existing tool. Do not expose unauthenticated Ollama publicly.

## Reproduce and stop

```bash
python3 -m unittest discover -s llm -v
python3 llm/bench.py --benchmark --rounds 3 > /tmp/ai381-results.jsonl
docker compose -f llm/compose.yaml down
```

Run the benchmark only against this local instance without other clients. Inspect
all three summaries and raw replies before reporting. The named volume survives down.

If the benchmark rejects cpu.max or memory.max, check
`docker info --format '{{.CgroupDriver}}'`. Use a host enforcing per-container
cgroup v2 limits. The smoke test remains independent of accounting.

## Verified local API and separate host measurements

On the cloud Linux host, Ollama 0.40.21 returned this subset of the actual
non-streaming response to the first English prompt in bench.py:

```json
{"model":"qwen2.5:3b","message":{"role":"assistant","content":"5"},"done":true,"done_reason":"stop","prompt_eval_count":50,"eval_count":2}
```

The Arabic attendance prompt returned "2". These checks cover direct Ollama
calls only. For the same request in a shell after exporting the variables above:

```bash
curl -fsS --max-time "$OLLAMA_TIMEOUT_SECONDS" "$OLLAMA_BASE_URL/api/chat" \
  -H 'Content-Type: application/json' \
  -d '{"model":"'"$OLLAMA_MODEL"'","messages":[{"role":"user","content":"Reply only with the number of absences remaining if 3 of 8 allowed absences were used."}],"stream":false,"keep_alive":"5m","options":{"temperature":0,"seed":42,"num_predict":96,"num_ctx":4096}}'
```

For a separate local experiment on a Linux Docker host with host-visible
Ollama PIDs and cgroup v2, run the following from the repository root.
The local experiment records actual limits. Keep it separate from the
strict 2-CPU benchmark. The rate here is an illustrative Lab 6 input.

```bash
python3 llm/local_measure.py > /tmp/ai381-local.jsonl
python3 llm/summarize.py /tmp/ai381-local.jsonl --usd-hour 0.216
```

The sampler reads Linux process accounting for Ollama and its direct children.
Do not run other clients or CLI probes during measurement. To verify the license
for each installed tag, run:

```bash
docker compose -f llm/compose.yaml exec -T ollama ollama show --license "$OLLAMA_MODEL"
docker compose -f llm/compose.yaml exec -T ollama ollama show --license "$COMPARE_MODEL"
```

## Agent integration and follow-up checks

The native scripts accept the server root or a trailing /v1. Ahmad's
StudentAgent uses the OpenAI-compatible interface and requires
`OLLAMA_BASE_URL=http://localhost:11434/v1` for a host process.
Use the cluster Service hostname instead of localhost across pods.
The 96-token setting belongs to the historical benchmark, not StudentAgent.

With Ollama running and the 3B tag installed, from this repository root:

```bash
python3 llm/advice.py
```

This checks for two numbered lines in the requested script and a normal stop.
Review relevance manually. For advice, request one short sentence per tip with
no introduction, allow 192 output tokens, and flag done_reason=length (or
finish_reason=length on /v1). See [six recorded responses](advice-results.jsonl).
This recommendation has not been applied to Ahmad's prompt.

For the cross-branch integration test, use Bash with uv and Git. This reads an
isolated copy of Ahmad's tested revision without switching branches or editing
his files. The test sends synthetic inputs through StudentAgent, Ollama and
StudentPredictionTool. Only the Part 1 HTTP transport is mocked. It checks
one POST to /predict, exact field values and the fixture grade 13.5.

```bash
set -e
git fetch origin ahmad/agent
d=$(mktemp -d)
git archive f86659f5b3921b3e1d56b8361879b0fa06611cb9 | tar -x -C "$d"
export UV_CACHE_DIR="$d/uv-cache"
uv venv "$d/.venv"
uv pip install --python "$d/.venv/bin/python" -r "$d/requirements.txt"
(cd "$d" && .venv/bin/python -m pytest -q)
OLLAMA_MODEL=qwen2.5:3b OLLAMA_BASE_URL=http://localhost:11434/v1 PYTHONPATH="$d" "$d/.venv/bin/python" llm/agent_smoke.py
```

For the real integration, Ahmad must configure PART1_API_BASE_URL in the
Agent process and verify the live prediction separately. Never use the mock
grade as evidence of prediction accuracy.
