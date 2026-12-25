
from types import SimpleNamespace

import pytest

from agent.agent import StudentAgent


class FakePredictionTool:
    def __init__(self):
        self.called = False
        self.received_data = None

    async def execute(self, student_data):
        self.called = True
        self.received_data = student_data

        return {
            "tool": "predict_student_grade",
            "predicted_grade": 14.25,
        }


class FakeLLMClient:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.chat = SimpleNamespace(
            completions=SimpleNamespace(
                create=self.create
            )
        )

    async def create(self, **kwargs):
        return next(self.responses)


@pytest.mark.asyncio
async def test_agent_uses_prediction_tool():
    student_data = {
        "studytime": 3,
        "failures": 0,
        "absences": 2,
        "Medu": 3,
        "Fedu": 2,
        "traveltime": 1,
        "goout": 3,
        "health": 4,
        "freetime": 2,
    }

    tool_call = SimpleNamespace(
        id="call_123",
        function=SimpleNamespace(
            name="predict_student_grade",
            arguments=__import__("json").dumps(student_data),
        ),
    )

    first_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    tool_calls=[tool_call],
                    model_dump=lambda **kwargs: {
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [],
                    },
                )
            )
        ]
    )

    second_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="The predicted grade is 14.25."
                )
            )
        ]
    )

    fake_client = FakeLLMClient([
        first_response,
        second_response,
    ])

    fake_tool = FakePredictionTool()

    agent = StudentAgent(
        prediction_tool=fake_tool,
        client=fake_client,
    )

    answer = await agent.chat(
        "Predict this student's final grade."
    )

    assert fake_tool.called is True
    assert fake_tool.received_data == student_data
    assert "14.25" in answer


@pytest.mark.asyncio
async def test_agent_normal_response_without_tool():
    fake_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="Hello! How can I help you?"
                )
            )
        ]
    )

    fake_client = FakeLLMClient([fake_response])

    agent = StudentAgent(client=fake_client)

    answer = await agent.chat("Hello")

    assert answer == "Hello! How can I help you?"
