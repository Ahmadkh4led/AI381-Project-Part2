
import json
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI
from opentelemetry.trace import Status, StatusCode

from agent.tools import StudentPredictionTool
from app.part1_client import Part1ClientError
from observability.tracing import get_tracer
from observability.metrics import AGENT_LLM_TOKENS

load_dotenv()

SYSTEM_PROMPT = """
You are a student performance assistant.

Rules:
- Use predict_student_grade when the user requests a grade prediction.
- Never invent prediction results.
- Ask for missing student information when needed.
- Never claim a prediction succeeded unless the tool returns a result.
- If the input data is invalid, explain what needs to be corrected.
"""


class StudentAgent:
    def __init__(
        self,
        prediction_tool=None,
        client=None,
        max_tool_rounds=3,
    ):
        self.client = client or AsyncOpenAI(
            base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434/v1",
            ),
            api_key=os.getenv("LLM_API_KEY", "ollama"),
        )

        self.model = os.getenv(
            "OLLAMA_MODEL",
            "qwen2.5:3b",
        )

        self.prediction_tool = (
            prediction_tool or StudentPredictionTool()
        )

        self.max_tool_rounds = max_tool_rounds

        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "predict_student_grade",
                    "description": (
                        "Predict a student's final grade using "
                        "the existing Part 1 model."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "studytime": {"type": "integer"},
                            "failures": {"type": "integer"},
                            "absences": {"type": "integer"},
                            "Medu": {"type": "integer"},
                            "Fedu": {"type": "integer"},
                            "traveltime": {"type": "integer"},
                            "goout": {"type": "integer"},
                            "health": {"type": "integer"},
                            "freetime": {"type": "integer"},
                        },
                        "required": [
                            "studytime",
                            "failures",
                            "absences",
                            "Medu",
                            "Fedu",
                            "traveltime",
                            "goout",
                            "health",
                            "freetime",
                        ],
                        "additionalProperties": False,
                    },
                },
            }
        ]

    async def chat(self, message: str) -> str:
        tracer = get_tracer()

        with tracer.start_as_current_span("agent.chat") as span:
            span.set_attribute(
                "agent.message_length",
                len(message),
            )
            span.set_attribute(
                "agent.model",
                self.model,
            )

            try:
                result = await self._chat(message)

                span.set_attribute(
                    "agent.status",
                    "success",
                )

                return result

            except Exception as exc:
                span.record_exception(exc)
                span.set_status(
                    Status(StatusCode.ERROR, str(exc))
                )
                raise

    async def _chat(self, message: str) -> str:
        tracer = get_tracer()

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ]

        for round_number in range(self.max_tool_rounds + 1):

            with tracer.start_as_current_span("llm.call") as span:
                span.set_attribute("llm.model", self.model)
                span.set_attribute(
                    "llm.round",
                    round_number + 1,
                )

                try:
                    response = await (
                        self.client.chat.completions.create(
                            model=self.model,
                            messages=messages,
                            tools=self.tools,
                            tool_choice="auto",
                        )
                    )

                    span.set_attribute("llm.status", "success")

                    usage = getattr(response, "usage", None)

                    if usage:
                        input_tokens = getattr(
                            usage,
                            "prompt_tokens",
                            None,
                        )
                        output_tokens = getattr(
                            usage,
                            "completion_tokens",
                            None,
                        )

                        if input_tokens is not None:
                            span.set_attribute(
                                "llm.tokens.input",
                                input_tokens,
                            )
                            AGENT_LLM_TOKENS.labels(
                                direction="input"
                            ).inc(input_tokens)

                        if output_tokens is not None:
                            span.set_attribute(
                                "llm.tokens.output",
                                output_tokens,
                            )
                            AGENT_LLM_TOKENS.labels(
                                direction="output"
                            ).inc(output_tokens)

                        if (
                            input_tokens is not None
                            and output_tokens is not None
                        ):
                            span.set_attribute(
                                "llm.tokens.total",
                                input_tokens + output_tokens,
                            )

                except Exception as exc:
                    span.record_exception(exc)
                    span.set_status(
                        Status(StatusCode.ERROR, str(exc))
                    )
                    raise

            assistant_message = response.choices[0].message

            tool_calls = getattr(
                assistant_message,
                "tool_calls",
                None,
            )

            if not tool_calls:
                content = assistant_message.content
                if isinstance(content, str) and content.strip():
                    return content

                # Never return an empty assistant response. This fallback is
                # deterministic and does not invent or imply a prediction.
                return (
                    "I can't provide a response right now. "
                    "Please rephrase your request or try again."
                )

            messages.append(
                assistant_message.model_dump(exclude_none=True)
            )

            for tool_call in tool_calls:
                if tool_call.function.name != "predict_student_grade":
                    raise ValueError(
                        "Unknown tool requested by the model"
                    )

                try:
                    student_data = json.loads(
                        tool_call.function.arguments
                    )
                except (json.JSONDecodeError, TypeError):
                    return (
                        "I couldn't understand the prediction data. "
                        "Please provide the student information again."
                    )

                try:
                    result = await self.prediction_tool.execute(
                        student_data
                    )

                except ValueError:
                    return (
                        "The student data is invalid. "
                        "Please check the required fields and their allowed values."
                    )

                except Part1ClientError:
                    raise

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                })

        return (
            "The agent reached its maximum number of tool calls. "
            "Please try again."
        )
