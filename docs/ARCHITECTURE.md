# Architecture (initial contract)

The final diagram must be updated to reflect the implementation actually deployed.

## Logical request flow

1. A user sends a natural-language request to the agent service.
2. Input guardrails validate input length and screen for prompt-injection/PII risks according to the documented policy.
3. The agent calls the configured Ollama LLM for interpretation and response generation.
4. When student-performance prediction is needed, the agent calls the **Part 1 FastAPI `/predict` endpoint** using the agreed feature schema.
5. The agent returns a response and emits traces/metrics for the LLM and tool calls.
6. Evaluation runs against a versioned golden set in CI. Deployment is promoted through GitOps/Argo CD only after required checks pass.
7. Grafana displays service golden signals, token usage and drift indicators; an SLO alert is configured and tested.

## Contracts to finalize

- Part 1 `/predict` input and response schema (must be read from the real Part 1 repository).
- Agent API request/response schema.
- Ollama model tag and endpoint.
- Trace instrumentation and metric names.
- Golden-set evaluation metric, threshold and regression policy.
- SLO target, measurement window and alert threshold.
- Kubernetes namespaces, service names, ports and resource requests/limits.

Do not treat this document as proof that any component is implemented. Replace this text with the final architecture diagram and verified deployment details.
