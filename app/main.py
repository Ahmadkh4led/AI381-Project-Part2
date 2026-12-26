import logging
import time

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from pydantic import BaseModel, Field

from agent.agent import StudentAgent
from app.part1_client import Part1ClientError
from observability.metrics import (
    AGENT_REQUESTS,
    AGENT_REQUEST_DURATION,
    AGENT_ERRORS,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Student Performance AI Agent",
    description="LLM Agent connected to the Part 1 prediction model",
    version="1.0.0",
)

agent = StudentAgent()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    response: str


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/metrics")
async def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    AGENT_REQUESTS.inc()
    start_time = time.perf_counter()

    try:
        answer = await agent.chat(request.message)
        return ChatResponse(response=answer)

    except Part1ClientError as exc:
        AGENT_ERRORS.inc()
        logger.exception("Part 1 prediction service failed")
        raise HTTPException(
            status_code=502,
            detail="The prediction service is currently unavailable.",
        ) from exc

    except Exception as exc:
        AGENT_ERRORS.inc()
        logger.exception("Agent request failed")
        raise HTTPException(
            status_code=500,
            detail="The AI agent could not process the request.",
        ) from exc

    finally:
        AGENT_REQUEST_DURATION.observe(
            time.perf_counter() - start_time
        )
