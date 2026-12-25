from fastapi.testclient import TestClient

import app.main as main
from app.part1_client import Part1ClientError

client = TestClient(main.app)


class FakeAgent:
    async def chat(self, message):
        return "The predicted final grade is 13.24."


class FailingAgent:
    async def chat(self, message):
        raise RuntimeError("Test failure")


class Part1FailingAgent:
    async def chat(self, message):
        raise Part1ClientError("Part 1 unavailable")


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_success(monkeypatch):
    monkeypatch.setattr(main, "agent", FakeAgent())

    response = client.post(
        "/chat",
        json={"message": "Predict this student's grade"}
    )

    assert response.status_code == 200
    assert "13.24" in response.json()["response"]


def test_chat_rejects_empty_message():
    response = client.post("/chat", json={"message": ""})
    assert response.status_code == 422


def test_chat_handles_agent_error(monkeypatch):
    monkeypatch.setattr(main, "agent", FailingAgent())

    response = client.post(
        "/chat",
        json={"message": "Hello"}
    )

    assert response.status_code == 500


def test_chat_handles_part1_error(monkeypatch):
    monkeypatch.setattr(main, "agent", Part1FailingAgent())

    response = client.post(
        "/chat",
        json={"message": "Predict grade"}
    )

    assert response.status_code == 502
