
import os

import httpx
from opentelemetry.trace import Status, StatusCode

from observability.tracing import get_tracer


class Part1ClientError(Exception):
    """Raised when the Part 1 prediction service fails."""


class Part1Client:
    def __init__(
        self,
        base_url: str | None = None,
        transport=None,
    ):
        self.base_url = (
            base_url
            or os.getenv(
                "PART1_API_BASE_URL",
                "http://localhost:8000",
            )
        ).rstrip("/")

        self.transport = transport

    async def predict(self, student_data: dict) -> dict:
        tracer = get_tracer()
        url = f"{self.base_url}/predict"

        with tracer.start_as_current_span("part1.predict") as span:
            span.set_attribute("part1.operation", "predict")

            try:
                async with httpx.AsyncClient(
                    timeout=10.0,
                    transport=self.transport,
                ) as client:
                    response = await client.post(
                        url,
                        json=student_data,
                    )

                span.set_attribute(
                    "http.response.status_code",
                    response.status_code,
                )

                response.raise_for_status()

                result = response.json()

                if "predicted_grade" not in result:
                    raise Part1ClientError(
                        "Part 1 response is missing predicted_grade"
                    )

                span.set_attribute("part1.status", "success")

                return result

            except httpx.HTTPError as exc:
                span.set_attribute("part1.status", "error")

                span.record_exception(exc)

                span.set_status(
                    Status(StatusCode.ERROR, str(exc))
                )

                raise Part1ClientError(
                    f"Part 1 API request failed: {exc}"
                ) from exc

            except Exception as exc:
                span.set_attribute("part1.status", "error")

                span.record_exception(exc)

                span.set_status(
                    Status(StatusCode.ERROR, str(exc))
                )

                raise
