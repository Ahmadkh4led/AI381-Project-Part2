# AI381 Project Part 2 — LLM and Agent Extension

A production-oriented extension of the AI381 Part 1 student-performance prediction service. This repository contains the LLM agent, model-serving integration, evaluation, guardrails, observability, GitOps deployment, and cost/model-selection documentation.

> **Integration requirement:** the agent must call the existing Part 1 `/predict` service as a tool. This repository does not replace or recreate the Part 1 model. Configure its address through `PART1_API_BASE_URL`.

## Team workstreams

| Member | Branch | Workstream |
|---|---|---|
| Saly | `sally/llm-serving` | Ollama/LLM serving, model experiments, model-selection memo, measured cost optimization |
| Zeina | `zeina/gitops` | Kubernetes manifests, Argo CD application and deployment integration |
| Ahmad | `ahmad/agent` | LLM agent, Part 1 prediction-tool integration, end-to-end request flow |
| Hala | `hala/evaluation` | Golden-set evaluation, CI evaluation gate, guardrails, Grafana/SLO coordination |

Each member must make their own commits using their own GitHub account for individual video evidence.

## System architecture

See the [AI381 Part 2 architecture diagram](docs/AI381_Part2_Architecture.svg) and the [architecture notes](docs/ARCHITECTURE.md). The diagram distinguishes locally tested application flow from deployment and observability integrations that are still being verified.

## Repository layout

- `agent/`: agent orchestration, prompts and tools (Ahmad)
- `app/`: Part 1 API client and shared application interfaces (Ahmad)
- `llm/`: Ollama configuration and serving notes (Saly)
- `evaluation/`: golden-set data and evaluation harness (Hala)
- `guardrails/`: PII, prompt-injection and input-limit controls (Hala)
- `observability/`: tracing, metrics, Grafana dashboards and SLO (Hala + Ahmad)
- `deploy/`: Kubernetes and Argo CD manifests (Zeina)
- `tests/`: automated tests
- `docs/`: architecture, runbook and team workflow
- `.github/workflows/`: CI workflows and evaluation gate

## Local setup

1. Clone the repository and check out your assigned branch.
2. Install the Python version and tools agreed by the team.
3. Create a virtual environment.
4. Install dependencies after the team finalizes the dependency set.
5. Copy `.env.example` to `.env` and set reachable local service endpoints.
6. Follow the component README files and `deploy/RUNBOOK.md` for deployment and verification.

Never commit secrets, tokens, passwords, local model weights, or real personal data.

## Configuration

See `.env.example`. In particular, `PART1_API_BASE_URL` must point to the reachable Part 1 FastAPI service. The current Kubernetes Agent ConfigMap points to `http://part1-api:8000` and Ollama at `http://ollama:11434/v1` with model `qwen2.5:3b`.

## Development workflow

1. Pull the latest `main`.
2. Work on your assigned branch; do not commit directly to `main`.
3. Make small, meaningful commits using your own GitHub account.
4. Push and open a Pull Request into `main`.
5. Include tests or reproducible verification notes.
6. Merge only after review and CI pass. Coordinate edits to shared files such as root dependencies, workflows, architecture and README.

See [docs/TEAM_WORKFLOW.md](docs/TEAM_WORKFLOW.md) for ownership, hand-offs and the PR checklist.

## Required project evidence

- LLM served with Ollama (or vLLM) and used by the agent.
- Agent calls the Part 1 `/predict` endpoint as a tool.
- Argo CD Application and valid Kubernetes manifests.
- Traces for LLM, retrieval (if RAG is implemented), and tool calls.
- Golden-set evaluation running in CI and blocking regressions.
- PII, prompt-injection and input-size guardrails.
- Grafana dashboard with golden signals, token metrics and drift; one SLO and alert.
- `COST.md` with measured unit costs and one before/after optimization.
- `MODEL_SELECTION.md` comparing at least two tested LLMs on quality, Arabic ability, latency, cost, license and data residency.
- 10-minute live demo and individual 6–8 minute videos.

## Current status

The team implementation has been merged into `main`, including the Agent and Part 1 prediction tool, Ollama serving configuration, Kubernetes/Argo CD manifests, evaluation, CI workflows, guardrails, and observability configuration/documentation.

The GitHub Actions workflows `Agent CI` and `Agent Live Evaluation` passed on the merge commit for the latest evaluation work. The live evaluation recorded 8/8 passing checks at the time of that run.

The Argo CD Application tracks `main` at `deploy/k8s`. A successful GitHub merge or CI run does not by itself prove that the Codespace Minikube cluster is currently deployed and healthy. Recheck Argo CD sync/health, Agent and Ollama pod readiness, live Agent-to-Part-1 prediction, and Grafana/Tempo data using `deploy/RUNBOOK.md` before the final demonstration.
