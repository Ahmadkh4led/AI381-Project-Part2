
import json
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agent.tools import StudentPredictionTool

load_dotenv()

SYSTEM_PROMPT = """
You are a student performance assistant.
Use predict_student_grade when the user requests a grade prediction.
Never invent prediction results.
Ask for missing student information when needed.
"""


class StudentAgent:
    def __init__(self, prediction_tool=None, client=None):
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
                            "studytime", "failures", "absences",
                            "Medu", "Fedu", "traveltime",
                            "goout", "health", "freetime",
                        ],
                        "additionalProperties": False,
                    },
                },
            }
        ]

    async def chat(self, message: str) -> str:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ]

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=self.tools,
            tool_choice="auto",
        )

        assistant_message = response.choices[0].message

        if not getattr(assistant_message, "tool_calls", None):
            return assistant_message.content or ""

        # Preserve the original assistant tool-call message.
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        for tool_call in assistant_message.tool_calls:
            if tool_call.function.name != "predict_student_grade":
                raise ValueError("Unknown tool requested by the model")

            student_data = json.loads(
                tool_call.function.arguments
            )

            result = await self.prediction_tool.execute(
                student_data
            )

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result),
            })

        final_response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
        )

        return (
            final_response.choices[0].message.content or ""
        )
