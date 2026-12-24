# LLM serving workstream (Saly)

Implement and document the chosen local LLM serving path.

## Scope
- Ollama deployment/configuration (or a justified alternative allowed by the project).
- At least two candidate models tested under the team's hardware constraints.
- Model tag, serving endpoint, health check, startup/pull instructions and resource measurements.
- Evidence for quality, Arabic ability, latency, cost, license and data residency in `../MODEL_SELECTION.md`.
- One measured before/after cost optimization recorded in `../COST.md`.

## First tasks
1. Confirm Lab 6 `choose_model.py` output and the laptop hardware constraints.
2. Test model startup and a representative Arabic/English prompt.
3. Publish endpoint and request/response contract for the Agent and Deployment workstreams.
4. Record reproducible resource and latency measurements.
