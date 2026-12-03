from agent.nodes import understand_intent


test_messages = [
    "Where is my order?",
    "Can I return my headphones?",
    "How long does shipping take?",
    "My product is damaged",
    "Tell me about your store"
]

for message in test_messages:

    state = {
        "customer_message": message
    }

    result = understand_intent(state)

    print("Question:", message)
    print("Intent:", result["intent"])
    print("-----------------------")