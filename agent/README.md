# Agent workstream (Ahmad)

Implement the orchestration layer and tool-calling flow.

## Scope
- Agent entry point and request/response schema.
- Ollama client integration (coordinate endpoint and model tag with Saly).
- Part 1 prediction tool client using the real `/predict` schema.
- Tool selection, validation, timeouts and error handling.
- Trace spans for agent, LLM and Part 1 tool calls.

## First tasks
1. Inspect the actual Part 1 repository and document the `/predict` schema.
2. Define a stable agent API contract.
3. Add a minimal deterministic test with mocked LLM and Part 1 API.
4. Integrate with Saly's tested Ollama endpoint once available.
