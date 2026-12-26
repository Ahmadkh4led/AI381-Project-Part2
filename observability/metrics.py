from prometheus_client import Counter, Histogram

# Total number of incoming agent requests
AGENT_REQUESTS = Counter(
    "agent_requests_total",
    "Total number of requests received by the AI agent",
)

# Time spent processing agent requests
AGENT_REQUEST_DURATION = Histogram(
    "agent_request_duration_seconds",
    "Time spent processing AI agent requests",
)

# Total number of failed agent requests
AGENT_ERRORS = Counter(
    "agent_errors_total",
    "Total number of failed AI agent requests",
)

# Total LLM tokens, separated by input and output
AGENT_LLM_TOKENS = Counter(
    "agent_llm_tokens_total",
    "Total number of LLM tokens",
    ["direction"],
)

# Total tool calls, separated by tool name and status
AGENT_TOOL_CALLS = Counter(
    "agent_tool_calls_total",
    "Total number of agent tool calls",
    ["tool", "status"],
)
