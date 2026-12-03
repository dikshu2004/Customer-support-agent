from typing import TypedDict, Optional

class AgentState(TypedDict):
    customer_message: str
    request_id: str
    intent: Optional[str]
    order_number: Optional[str]
    customer_email: Optional[str]
    order_details: Optional[dict]
    retrieved_chunks: Optional[list]
    reply: Optional[str]
    status: Optional[str]