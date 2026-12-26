"""Run with Ahmad's Agent dependencies and its checkout on PYTHONPATH."""
import asyncio
import json
import os

import httpx
from agent.agent import StudentAgent
from agent.tools import StudentPredictionTool
from app.part1_client import Part1Client


async def main():
    data = dict(studytime=2, failures=0, absences=2, Medu=3, Fedu=2,
                traveltime=1, goout=3, health=4, freetime=2)
    calls = []

    def predict(request):
        if request.method != "POST" or request.url.path != "/predict":
            raise ValueError("Unexpected Part 1 route")
        calls.append(json.loads(request.content))
        return httpx.Response(200, json={"predicted_grade": 13.5})

    client = Part1Client(base_url="http://part1.invalid", transport=httpx.MockTransport(predict))
    agent = StudentAgent(prediction_tool=StudentPredictionTool(client=client))
    try:
        answer = await agent.chat("Predict my final grade using predict_student_grade. "
                                  "Report the exact returned grade. Data: " + json.dumps(data))
        print("Synthetic tool calls:", len(calls), "Answer:", answer)
        if calls != [data] or "13.5" not in answer:
            raise ValueError("Expected one exact synthetic tool call and its grade")
    finally:
        await agent.client.close()


if __name__ == "__main__":
    os.environ["OLLAMA_BASE_URL"] = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/").removesuffix("/v1") + "/v1"
    asyncio.run(main())
