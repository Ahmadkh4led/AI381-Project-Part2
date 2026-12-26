# AI381 Part 2 – System Architecture

![AI381 Part 2 architecture](AI381_Part2_Architecture.svg)

## Implemented and locally tested

- FastAPI Agent exposes `POST /chat` and `GET /health`.
- The Agent uses Ollama through its OpenAI-compatible API.
- The Agent can call the Part 1 FastAPI `/predict` service through the `predict_student_grade` tool.
- Pydantic input validation and error handling are implemented.
- OpenTelemetry spans cover the Agent request, LLM calls, prediction tool, and Part 1 HTTP request.
- The local end-to-end Agent → Part 1 prediction flow was tested successfully.

## Deployment and observability status

The lower section of the diagram represents the target deployment/integration architecture. Kubernetes/Minikube, Argo CD GitOps synchronization, and Grafana/Tempo integration must be treated as in progress until the corresponding deployments and connections are verified in the shared cluster.

## Request flow

1. A user sends a natural-language request to the Agent using `POST /chat`.
2. The Agent validates the request and orchestrates the LLM interaction.
3. The Agent communicates with Ollama through its OpenAI-compatible API.
4. When a grade prediction is needed, the Agent invokes `predict_student_grade`.
5. The tool sends the student features to the real Part 1 FastAPI `/predict` endpoint.
6. The Part 1 model returns the prediction; the Agent formats the result for the user.
7. OpenTelemetry tracing records the Agent, LLM, tool, and Part 1 request spans. Export to Grafana/Tempo remains subject to integration verification.

## Deployment assumptions to verify

- Final Ollama model tag and endpoint.
- Final Agent and Part 1 container image references.
- Kubernetes namespace, Service names, and ports.
- Argo CD Application path and synchronization health.
- OTLP endpoint and Grafana/Tempo connectivity.
- Golden-set evaluation gate, SLO, alerting, and drift metrics.

This diagram is a living architecture overview. Update component status only after successful verification; a manifest or placeholder alone does not prove a deployment is running.
