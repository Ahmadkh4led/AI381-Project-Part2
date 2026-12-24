# Observability workstream (Hala + Ahmad)

Coordinate trace instrumentation and dashboard requirements.

Required coverage:
- Traces for LLM calls, retrieval (if RAG is implemented), and Part 1 tool calls.
- Golden signals: latency, traffic, errors and saturation.
- Token input/output metrics.
- A drift indicator tied to an identified signal and a documented method.
- One SLO with a testable alert.

Ahmad provides trace instrumentation points and event semantics from the agent; Hala builds dashboards, SLO and alert verification. Record actual metric names and screenshots only after implementation.
