# Observability workstream (Hala + Ahmad)

Coordinate trace instrumentation and dashboard requirements.

Required coverage:
- Traces for LLM calls, retrieval (if RAG is implemented), and Part 1 tool calls.
- Golden signals: latency, traffic, errors and saturation.
- Token input/output metrics.
- A drift indicator tied to an identified signal and a documented method.
- One SLO with a testable alert.

Ahmad provides trace instrumentation points and event semantics from the agent; Hala builds dashboards, SLO and alert verification. Record actual metric names and screenshots only after implementation.

## Dashboard and monitoring

The Grafana dashboard is provisioned through a Kubernetes
ConfigMap and uses the existing Prometheus data source.

It includes eight panels:
- Total requests and request rate.
- P95 latency and error rate.
- Tool calls and LLM token usage.
- Error-rate drift indicator.
- Agent CPU utilization relative to its CPU limit.

The PodMonitor scrapes the agent every 15 seconds.

The drift indicator compares the error rate during the
last 30 minutes against the preceding 24 hours, requiring
at least 10 requests in each window. It is an operational
drift proxy, not a direct model-distribution drift test.

## Service Level Objectives

Measurement window: rolling 24 hours.

| SLO | Target | Calculation |
|---|---|---|
| Request success | At least 95% | 1 - errors / requests |
| Mean request latency | At most 120 seconds | duration sum / duration count |
| Scrape availability | At least 99% | successful scrape samples / observed samples |

The latency target is provisional and based on the
observed CPU-only response times of approximately 75-82 seconds.

No-traffic periods are not counted as successful request
performance. Scrape availability is a proxy for service
availability, and missing targets require separate detection.

The current P95 histogram has a maximum finite bucket of
10 seconds. It cannot quantify tail latency above that limit.

## Alert rules

- AgentHighErrorRate: over 5% errors in 5 minutes,
  with at least five requests, for two minutes.
- AgentHighLatency: mean latency over 120 seconds in
  5 minutes, with at least five requests, for two minutes.
- AgentUnavailable: missing or unavailable scrape target
  for two minutes.

The availability alert was observed firing while the
agent was unavailable. Other alert rules were loaded
successfully; their firing behavior needs further testing.

## Tempo and OpenTelemetry

Tempo 2.9.0 is installed using Helm chart 1.24.4.
The chart is deprecated and used here for local testing.
Trace storage is ephemeral.

The existing agent instrumentation exports via OTLP HTTP:

http://tempo.monitoring.svc.cluster.local:4318/v1/traces

Grafana queries Tempo using port 3200.

Four span types were verified in the Tempo API:
- agent.chat
- llm.call
- agent.tool.predict_student_grade
- part1.predict

Live agent trace ID:
264b348dc580c67e1055b177b0914977

Controlled prediction trace ID:
2297a9c63b31a13d7f9200d57c0e3377

The prediction trace used mock HTTP for Part 1.
The deployed Part 1 image could not be pulled due to
GHCR authorization failure.

## Verification results

- Agent health endpoint returned OK.
- Prometheus reported agent up = 1.
- Grafana displayed actual request, latency, error,
  token and CPU utilization data.
- Two live requests produced zero recorded errors,
  565 input tokens and 164 output tokens.
- AgentUnavailable firing was confirmed in Prometheus.
- Tempo received agent and prediction-tool traces.
- Drift had insufficient historical data.
- Successful deployed Part 1 predictions remain unverified.


## Installation and verification guide

Prerequisites: Minikube, Helm, Argo CD, and an existing
kube-prometheus-stack release in namespace monitoring.

1. Install Tempo using the provided Helm values:

   helm upgrade --install tempo grafana/tempo --version 1.24.4 -n monitoring -f observability/tempo/values.yaml

2. Apply monitoring configuration:

   kubectl apply -f observability/k8s/

3. Deploy the agent through the existing Argo CD application.
   Restart its pod after the OTLP ConfigMap changes.

4. Open Grafana and Prometheus using port forwarding:

   kubectl -n monitoring port-forward svc/monitoring-grafana 3001:80

   kubectl -n monitoring port-forward svc/monitoring-kube-prometheus-prometheus 9090:9090

   kubectl -n monitoring port-forward svc/tempo 3200:3200

5. Open Grafana at http://localhost:3001 and select
   Student Performance Agent.

6. Open Explore, select Student Agent Tempo and search
   for traces from student-performance-agent.

7. Verify alert rules at http://localhost:9090/alerts.

For Minikube installations without a standalone kubectl
binary, replace kubectl with minikube kubectl --.

The Helm chart repository must be added first:
helm repo add grafana https://grafana.github.io/helm-charts


## Local Part 1 Integration Verification

- Part 1 was built locally from the original project repository.
- Kubernetes deployment completed successfully.
- Health endpoint: HTTP 200.
- Direct prediction from inside the Agent pod: HTTP 200.
- Predicted grade: 13.59.
- Agent tool calls: 1 successful and 2 failed.
- Full chat requests encountered HTTP 502 and a 300-second timeout.
- No matching recent Part 1 trace was returned.
- Minikube memory usage reached approximately 89%.

Internal connectivity and prediction were verified.
Full end-to-end chat verification remains incomplete.
The evaluation gate remains unchanged.

### Successful End-to-End Verification

Following the earlier unsuccessful attempts, the local
Minikube Docker memory limit was increased from 6GB to 10GB.

- Full Agent chat request: HTTP 200.
- Predicted grade: 13.59.
- Response time: 117.576553 seconds.
- Successful tool calls: 2.
- Failed tool calls: 2 (earlier attempts).
- Part 1 prediction span duration: approximately 115ms.
- Real integration trace ID:
  20e70837ace4eac56e5d873e38902438

All required agent, LLM, tool and Part 1 spans were
verified in Tempo.

End-to-end integration: PASS.

The memory adjustment was local. No application code,
model or evaluation threshold was changed.

Part 1 source commit: cf36f28e9c94a5c5c843364c476ff259c0e2df7c
