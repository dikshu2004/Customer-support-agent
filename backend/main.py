
from fastapi import FastAPI
from pydantic import BaseModel
from uuid import uuid4
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(title="North Electronics Support API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SupportRequest(BaseModel):
    message: str


@app.get("/")
def home():
    return {"message": "North Electronics Support API is running!"}


@app.post("/api/support-requests")
def create_support_request(request: SupportRequest):
    request_id = str(uuid4())

    return {
        "request_id": request_id,
        "status": "answered",
        "reply": f"We received your message: {request.message}",
        "sources": []
    }
