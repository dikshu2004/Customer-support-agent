from agent.nodes import order_lookup


state = {
    "customer_message": "Where is my order?",
    "request_id": "REQ-002",
    "intent": "order_tracking",

    "order_number": "NES-1001",
    "customer_email": "aarav@example.com",

    "order_details": None,
    "retrieved_chunks": None,
    "reply": None,
    "status": None
}


result = order_lookup(state)

print("Order lookup result:")
print(result)