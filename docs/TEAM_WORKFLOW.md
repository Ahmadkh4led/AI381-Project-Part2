# Team workflow and hand-off contract

## Ownership

- Saly: `llm/`, LLM serving configuration and `MODEL_SELECTION.md` / cost measurements.
- Zeina: `deploy/`, Kubernetes and Argo CD.
- Ahmad: `agent/` and Part 1 API integration in `app/`.
- Hala: `evaluation/`, `guardrails/`, and observability dashboard/SLO work under `observability/`.

Shared files such as root README, dependencies, CI workflows, and architecture diagrams require a brief team agreement before editing.

## Suggested hand-offs

1. **Saly → Ahmad / Zeina:** record the tested model tag, Ollama endpoint, API request/response shape, resource usage, startup instructions and any memory constraints. The selected model must be validated on the actual laptop/cluster environment.
2. **Ahmad → Hala:** document the agent request/response schema, tool-call event names, error behavior, and a deterministic way to run a test request.
3. **Ahmad + Saly → Zeina:** provide service names, ports, health checks, environment variables and resource requirements for deployment.
4. **Hala → team:** provide the golden-set format, evaluation command, guardrail behavior, dashboard panels, SLO definition and alert test procedure.
5. **All → Ahmad for integration coordination:** open PRs with tests and a short verification record. Ahmad coordinates integration; component authors remain responsible for fixing their code.

These are hand-offs, not a requirement to block all parallel work. Each member should start independent scaffolding and tests immediately.

## Pull request checklist

- [ ] Scope matches the assigned workstream.
- [ ] No secrets, credentials, or real personal data are committed.
- [ ] Tests or a reproducible manual verification are included.
- [ ] Configuration and resource requirements are documented.
- [ ] No unrelated files were changed.
- [ ] CI passes.
- [ ] README/runbook/architecture are updated if behavior changed.

## Branch rules

- `main` is the integrated submission branch.
- Each member's assigned branch is a shared workstream branch.
- Use Pull Requests into `main`; do not commit directly to `main`.
- Prefer small PRs. Keep branch commits attributable to the person who actually wrote the work.
