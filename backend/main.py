from contextlib import asynccontextmanager
from uuid import uuid4
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent.graph import agent_graph
from database import close_pool, init_pool
from session_store import (
    get_conversation,
    init_support_tables,
    save_conversation_turn,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_pool()
    init_support_tables()
    try:
        yield
    finally:
        close_pool()


def _get_allowed_origins() -> list[str]:
    origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
    raw_env = ",".join(
        filter(None, [os.getenv("ALLOWED_ORIGINS", ""), os.getenv("FRONTEND_URL", "")])
    )
    for item in raw_env.split(","):
        cleaned = item.strip().rstrip("/")
        if cleaned and cleaned not in origins:
            origins.append(cleaned)
    return origins


app = FastAPI(title="North Electronics Support API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SupportRequest(BaseModel):
    message: str = Field(..., min_length=1)


class SupportResponse(BaseModel):
    request_id: str
    status: str
    reply: str
    sources: list[str] = []


def run_agent_turn(
    request_id: str,
    message: str,
    previous: dict | None = None,
) -> SupportResponse:
    prev = previous or {}
    clean_message = message.strip()

    result = agent_graph.invoke(
        {
            "customer_message": clean_message,
            "request_id": request_id,
            "intent": None,
            "previous_status": prev.get("status"),
            "order_number": prev.get("order_number"),
            "customer_email": prev.get("customer_email"),
            "order_details": None,
            "retrieved_chunks": None,
            "sources": [],
            "reply": None,
            "status": None,
        }
    )

    final_status = result.get("status") or "answered"
    final_reply = result.get("reply") or "I could not generate a response right now."
    final_sources = result.get("sources") or []

    save_conversation_turn(
        request_id=request_id,
        customer_message=clean_message,
        assistant_reply=final_reply,
        status=final_status,
        order_number=result.get("order_number"),
        customer_email=result.get("customer_email"),
        sources=final_sources,
    )

    return SupportResponse(
        request_id=request_id,
        status=final_status,
        reply=final_reply,
        sources=final_sources,
    )


@app.get("/")
def home():
    return {"message": "North Electronics Support API is running!"}


@app.post("/api/support-requests", response_model=SupportResponse)
def create_support_request(request: SupportRequest):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    request_id = f"NE-{uuid4().hex[:8].upper()}"
    return run_agent_turn(request_id=request_id, message=request.message)


@app.post("/api/support-requests/{request_id}/messages", response_model=SupportResponse)
def continue_support_request(request_id: str, request: SupportRequest):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    session = get_conversation(request_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Support request not found.")

    return run_agent_turn(
        request_id=request_id,
        message=request.message,
        previous=session,
    )