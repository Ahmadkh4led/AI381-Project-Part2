
from pydantic import ValidationError
from opentelemetry.trace import Status, StatusCode

from app.part1_client import Part1Client
from guardrails.student_input import StudentPredictionInput
from observability.tracing import get_tracer
from observability.metrics import AGENT_TOOL_CALLS


class StudentPredictionTool:
    """Tool that validates input before calling the Part 1 model."""

    name = "predict_student_grade"

    description = (
        "Predict a student's final grade using the existing "
        "Part 1 Student Performance Prediction model."
    )

    def __init__(self, client: Part1Client | None = None):
        self.client = client or Part1Client()

    async def execute(self, student_data: dict) -> dict:
        tracer = get_tracer()

        with tracer.start_as_current_span(
            "agent.tool.predict_student_grade"
        ) as span:
            span.set_attribute("tool.name", self.name)

            try:
                validated_data = StudentPredictionInput.model_validate(
                    student_data
                )

                span.set_attribute("tool.validation", "success")

                result = await self.client.predict(
                    validated_data.model_dump()
                )

                span.set_attribute("tool.status", "success")

                AGENT_TOOL_CALLS.labels(
                    tool=self.name,
                    status="success",
                ).inc()

                return {
                    "tool": self.name,
                    "predicted_grade": result["predicted_grade"],
                }

            except ValidationError as exc:
                span.set_attribute("tool.validation", "failed")
                span.set_attribute("tool.status", "error")
                span.record_exception(exc)
                span.set_status(
                    Status(StatusCode.ERROR, "Invalid student data")
                )

                AGENT_TOOL_CALLS.labels(
                    tool=self.name,
                    status="error",
                ).inc()

                raise ValueError(
                    "Invalid student data. Check required fields and allowed values."
                ) from exc

            except Exception as exc:
                span.set_attribute("tool.status", "error")
                span.record_exception(exc)
                span.set_status(
                    Status(StatusCode.ERROR, str(exc))
                )

                AGENT_TOOL_CALLS.labels(
                    tool=self.name,
                    status="error",
                ).inc()

                raise
