
import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agent.agent import StudentAgent
from app.part1_client import Part1ClientError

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


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        answer = await agent.chat(request.message)
        return ChatResponse(response=answer)

    except Part1ClientError as exc:
        logger.exception("Part 1 prediction service failed")
        raise HTTPException(
            status_code=502,
            detail="The prediction service is currently unavailable.",
        ) from exc

    except Exception as exc:
        logger.exception("Agent request failed")
        raise HTTPException(
            status_code=500,
            detail="The AI agent could not process the request.",
        ) from exc
