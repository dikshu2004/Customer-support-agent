
from langgraph.graph import StateGraph, START, END

from agent.state import AgentState
from agent.nodes import (
    understand_intent,
    route_by_intent,
    order_lookup,
    format_order_response,
    policy_search,
    human_handoff,
    generate_policy_response
)

# Create graph
graph_builder = StateGraph(AgentState)

# Register nodes
graph_builder.add_node("understand_intent", understand_intent)
graph_builder.add_node("order_lookup", order_lookup)
graph_builder.add_node(
    "format_order_response",
    format_order_response
)
graph_builder.add_node(
    "generate_policy_response",
    generate_policy_response
)
graph_builder.add_node("policy_search", policy_search)
graph_builder.add_node("human_handoff", human_handoff)
# Start workflow

graph_builder.add_edge(START, "understand_intent")
graph_builder.add_edge(
    "order_lookup",
    "format_order_response"
)

graph_builder.add_edge(
    "format_order_response",
    END
)


# Conditional routing
graph_builder.add_conditional_edges(
    "understand_intent",
    route_by_intent,
    {
        "order_lookup": "order_lookup",
        "policy_search": "policy_search",
        "human_handoff": "human_handoff"
    }
)

# End after order lookup
graph_builder.add_edge("order_lookup", END)
graph_builder.add_edge(
    "policy_search",
    "generate_policy_response"
)

graph_builder.add_edge("generate_policy_response", END)
graph_builder.add_edge("human_handoff", END)

# Compile graph
agent_graph = graph_builder.compile()
