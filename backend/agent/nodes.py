import logging
import re
from typing import Optional

from groq import APIConnectionError, APIError, APITimeoutError, RateLimitError
from psycopg.rows import dict_row

from agent.llm import llm
from agent.state import AgentState
from database import get_connection
from rag.embeddings import generate_embedding
from rag.vector_store import search_similar_chunks

logger = logging.getLogger(__name__)

ORDER_PATTERN = re.compile(r"\b(NES-\d+)\b", re.IGNORECASE)
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def extract_order_entities(
    message: str, state: AgentState
) -> tuple[Optional[str], Optional[str], bool, bool]:
    order_match = ORDER_PATTERN.search(message)
    email_match = EMAIL_PATTERN.search(message)

    new_order_found = order_match is not None
    new_email_found = email_match is not None

    order_number = order_match.group(1).upper() if order_match else state.get("order_number")
    customer_email = email_match.group(0) if email_match else state.get("customer_email")
    return order_number, customer_email, new_order_found, new_email_found


def understand_intent(state: AgentState):
    raw_message = state["customer_message"]
    message = raw_message.lower()

    order_number, customer_email, new_order_found, new_email_found = extract_order_entities(
        raw_message, state
    )

    # If the previous turn asked for order details and the user just supplied them,
    # stay on order_tracking instead of falling back to general_query.
    if state.get("previous_status") == "needs_information" and (new_order_found or new_email_found):
        intent = "order_tracking"
    elif "order" in message or new_order_found:
        intent = "order_tracking"
    elif "return" in message:
        intent = "return_policy"
    elif "shipping" in message or "delivery" in message:
        intent = "shipping_policy"
    elif "damaged" in message or "broken" in message or "human" in message:
        intent = "human_support"
    else:
        intent = "general_query"

    return {
        "intent": intent,
        "order_number": order_number,
        "customer_email": customer_email,
    }


def route_by_intent(state: AgentState):
    intent = state["intent"]

    if intent == "order_tracking":
        return "order_lookup"
    if intent in ["return_policy", "shipping_policy", "general_query"]:
        return "policy_search"
    return "human_handoff"


def order_lookup(state: AgentState):
    order_number = state.get("order_number")
    customer_email = state.get("customer_email")

    if not order_number or not customer_email:
        return {
            "order_details": None,
            "status": "needs_information",
            "sources": [],
            "reply": "Please provide your order number (for example, NES-1001) and your registered email address so I can look up your order.",
        }

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT
                    o.order_number,
                    o.order_date,
                    o.order_status,
                    o.total_amount,
                    c.name AS customer_name,
                    d.tracking_number,
                    d.courier_name,
                    d.delivery_status,
                    d.estimated_delivery,
                    d.delivered_at
                FROM orders o
                JOIN customers c
                    ON o.customer_id = c.customer_id
                LEFT JOIN deliveries d
                    ON o.order_id = d.order_id
                WHERE o.order_number = %s
                AND LOWER(c.email) = LOWER(%s)
                """,
                (order_number, customer_email),
            )
            order = cur.fetchone()

    if order is None:
        return {
            "order_details": None,
            "status": "needs_information",
            "sources": [],
            "reply": "I couldn't find an order matching that order number and email address. Please double-check both details and try again.",
        }

    return {"order_details": order}


def route_after_order_lookup(state: AgentState):
    if state.get("order_details"):
        return "format_order_response"
    return "end"


def format_order_response(state: AgentState):
    order = state.get("order_details")
    if not order:
        return {}

    reply = f"Your order {order['order_number']} status is {order['order_status']}."

    if order.get("delivery_status"):
        reply += f" Delivery status: {order['delivery_status'].replace('_', ' ')}."
    if order.get("courier_name"):
        reply += f" Courier: {order['courier_name']}."
    if order.get("tracking_number"):
        reply += f" Tracking number: {order['tracking_number']}."
    if order.get("estimated_delivery"):
        reply += f" Estimated delivery: {order['estimated_delivery'].strftime('%d %b %Y, %I:%M %p')}."

    return {
        "reply": reply,
        "status": "answered",
        "sources": [],
    }


def policy_search(state: AgentState):
    query_embedding = generate_embedding(state["customer_message"])
    results = search_similar_chunks(query_embedding)
    return {"retrieved_chunks": results}


def generate_policy_response(state: AgentState):
    message = state["customer_message"]
    chunks = state.get("retrieved_chunks") or []

    if not chunks:
        return {
            "reply": (
                "I couldn't find store policy information matching that question. "
                "You can ask me about North Electronics orders, shipping, returns, "
                "payments, or warranty, or contact our support team for further help."
            ),
            "status": "needs_information",
            "sources": [],
        }

    context = "\n\n".join(chunk["content"] for chunk in chunks)
    sources = list(dict.fromkeys(chunk["source"] for chunk in chunks if chunk.get("source")))

    prompt = f"""
    You are a customer support assistant for North Electronics Store.

    Answer the customer's question using ONLY the information provided in the context.

    Rules:
    - Do not invent policy details.
    - If information is missing or marked TBD, say it is currently unavailable.
    - Do not promise refunds.
    - Keep your answer simple and helpful.
    - Only provide instructions explicitly mentioned in the context.
    - Do not assume or describe a return procedure if it is not documented.
    - If the context does not contain enough information, clearly say so.
    - Never claim that you can start, initiate, or process a return.

    Context:
    {context}

    Customer question:
    {message}
    """

    try:
        response = llm.invoke(prompt)
        reply_text = str(getattr(response, "content", "") or "").strip()
    except RateLimitError:
        logger.warning(
            "Groq API rate limit reached for request_id=%s",
            state.get("request_id"),
        )
        return {
            "reply": (
                "Our support assistant is handling high traffic right now. "
                "Please try again in a moment, or reach out to our human support team with your request ID."
            ),
            "status": "human_support",
            "sources": [],
        }
    except (APITimeoutError, APIConnectionError) as exc:
        logger.warning(
            "Groq API connectivity/timeout error (%s) for request_id=%s",
            type(exc).__name__,
            state.get("request_id"),
        )
        return {
            "reply": (
                "Our support assistant timed out while preparing your answer. "
                "Please try again shortly, or contact our human support team with your request ID."
            ),
            "status": "human_support",
            "sources": [],
        }
    except (APIError, Exception) as exc:
        logger.error(
            "Groq API error (%s) for request_id=%s",
            type(exc).__name__,
            state.get("request_id"),
        )
        return {
            "reply": (
                "Our AI assistant is temporarily unavailable. "
                "Please contact our human support team with your request ID for assistance."
            ),
            "status": "human_support",
            "sources": [],
        }

    if not reply_text:
        return {
            "reply": (
                "I could not generate a complete answer right now. "
                "Please contact our human support team with your request ID for assistance."
            ),
            "status": "human_support",
            "sources": [],
        }

    return {
        "reply": reply_text,
        "status": "answered",
        "sources": sources,
    }



def human_handoff(state: AgentState):
    return {
        "reply": "This issue needs attention from our human support team. Please reach out to our support specialists with your request ID for further assistance.",
        "status": "human_support",
        "sources": [],
    }