
from app.part1_client import Part1Client


class StudentPredictionTool:
    """Tool that uses the Part 1 model to predict a student's grade."""

    name = "predict_student_grade"

    description = (
        "Predict a student's final grade using the existing "
        "Part 1 Student Performance Prediction model."
    )

    def __init__(self, client: Part1Client | None = None):
        self.client = client or Part1Client()

    async def execute(self, student_data: dict) -> dict:
        result = await self.client.predict(student_data)

        return {
            "tool": self.name,
            "predicted_grade": result["predicted_grade"],
        }
