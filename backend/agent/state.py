from typing import Optional, TypedDict


class AgentState(TypedDict):
    customer_message: str
    request_id: str
    intent: Optional[str]
    previous_status: Optional[str]
    order_number: Optional[str]
    customer_email: Optional[str]
    order_details: Optional[dict]
    retrieved_chunks: Optional[list]
    sources: Optional[list[str]]
    reply: Optional[str]
    status: Optional[str]