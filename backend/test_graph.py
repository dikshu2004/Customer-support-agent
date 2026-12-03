
from agent.graph import agent_graph
messages = [
    "Where is my order?",
    "Can I return my headphones?",
    "How long does shipping take?",
    "My product is damaged",
    "What payment methods do you accept?"
]

for message in messages:

    print("\nTesting message:", message)
  

    result = agent_graph.invoke({
        "customer_message": message,
        "request_id": "REQ-001",
        "intent": None,
        "order_number": "NES-1001",
        "customer_email": "aarav@example.com",
        "order_details": None,
        "retrieved_chunks": None,
        "reply": None,
        "status": None
    })

    print("Question:", message)
    print("Intent:", result.get("intent"))
    print("Order Details:", result.get("order_details"))
    print("Retrieved Chunks:", result.get("retrieved_chunks"))
    print("Reply:", result.get("reply"))
    print("Status:", result.get("status"))
    print("-------------------------")