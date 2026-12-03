from agent.state import AgentState
from database import get_connection
# from psycopg2.extras import RealDictCursor  # pyright: ignore[reportMissingModuleSource]
from psycopg.rows import dict_row
from rag.embeddings import generate_embedding
from rag.vector_store import search_similar_chunks
from agent.llm import llm
def understand_intent(state: AgentState):

    message = state["customer_message"].lower()

    if "order" in message:
        intent = "order_tracking"

    elif "return" in message:
        intent = "return_policy"

    elif "shipping" in message or "delivery" in message:
        intent = "shipping_policy"

    elif "damaged" in message or "broken" in message:
        intent = "human_support"

    else:
        intent = "general_query"

    return {
        "intent": intent
    }

def route_by_intent(state: AgentState):

    intent = state["intent"]

    if intent == "order_tracking":
        return "order_lookup"

    elif intent in ["return_policy", "shipping_policy", "general_query"]:
        return "policy_search"

    elif intent == "human_support":
        return "human_handoff"
  

def order_lookup(state: AgentState):

    order_number = state.get("order_number")
    customer_email = state.get("customer_email")

    # print("DEBUG order_number:", repr(order_number))
    # print("DEBUG customer_email:", repr(customer_email))

    # Check whether required information is available
    if not order_number or not customer_email:
        return {
            "status": "needs_information",
            "reply": "Please provide your order number and registered email address."
        }
         
         
    # Connect to PostgreSQL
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
                (order_number, customer_email)
            )

            order = cur.fetchone()

    if order is None:
        return {
            "status": "needs_information",
            "reply": "I couldn't verify an order with those details. Please check your order number and registered email."
        }

    return {
        "order_details": order
    }
def format_order_response(state: AgentState):

    order = state.get("order_details")

    # Check whether order details are available
    if not order:
        return {}

    order_number = order["order_number"]
    order_status = order["order_status"]
    delivery_status = order.get("delivery_status")
    courier_name = order.get("courier_name")
    tracking_number = order.get("tracking_number")
    estimated_delivery = order.get("estimated_delivery")

    # Prepare customer response
    reply = f"Your order {order_number} status is {order_status}."

    if delivery_status:
        reply += f" It is currently {delivery_status.replace('_', ' ')}."

    if courier_name:
        reply += f" Courier: {courier_name}."

    if tracking_number:
        reply += f" Tracking number: {tracking_number}."

    if estimated_delivery:
        reply += f" Estimated delivery: {estimated_delivery.strftime('%d %b %Y, %I:%M %p')}."

    return {
        "reply": reply,
        "status": "answered"
    }
def policy_search(state: AgentState):

    # Get customer question
    message = state["customer_message"]

    # Generate question embedding
    query_embedding = generate_embedding(message)

    # Search relevant policy chunks
    results = search_similar_chunks(query_embedding)

    # Return retrieved information to shared state
    return {
        "retrieved_chunks": results
    }
def generate_policy_response(state: AgentState):

    message = state["customer_message"]
    chunks = state.get("retrieved_chunks") or []

    context = "\n\n".join(
        chunk["content"] for chunk in chunks
    )

    prompt = f"""
    You are a customer support assistant for North Electronics Store.

    Answer the customer's question using ONLY the information
    provided in the context.

    Rules:
    - Do not invent policy details.
    - If information is missing or marked TBD, say it is currently unavailable.
    - Do not promise refunds.
    - Keep your answer simple and helpful.
    - Only provide instructions explicitly mentioned in the context.
- Do not assume or describe a return procedure if it is not documented.
- If the context does not contain enough information, clearly say so.
- Do not combine unrelated policies to answer a question.
- Never claim that you can start, initiate, or process a return.
- Never promise to perform an action on behalf of the customer.
- Do not offer services that are not explicitly described in the context.
- If the customer asks how to initiate a return, say that the procedure is not documented.

    Context:
    {context}

    Customer question:
    {message}
    """

    response = llm.invoke(prompt)

    return {
        "reply": response.content,
        "status": "answered"
    }
def human_handoff(state: AgentState):

    return {
        "reply": "I'm sorry to hear that your product is damaged. Please contact our human support team for further assistance.",
        "status": "human_support"
    }