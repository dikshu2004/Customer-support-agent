from langgraph.graph import END, START, StateGraph

from agent.nodes import (
    format_order_response,
    generate_policy_response,
    human_handoff,
    order_lookup,
    policy_search,
    route_after_order_lookup,
    route_by_intent,
    understand_intent,
)
from agent.state import AgentState

graph_builder = StateGraph(AgentState)

graph_builder.add_node("understand_intent", understand_intent)
graph_builder.add_node("order_lookup", order_lookup)
graph_builder.add_node("format_order_response", format_order_response)
graph_builder.add_node("policy_search", policy_search)
graph_builder.add_node("generate_policy_response", generate_policy_response)
graph_builder.add_node("human_handoff", human_handoff)

graph_builder.add_edge(START, "understand_intent")

graph_builder.add_conditional_edges(
    "understand_intent",
    route_by_intent,
    {
        "order_lookup": "order_lookup",
        "policy_search": "policy_search",
        "human_handoff": "human_handoff",
    },
)

graph_builder.add_conditional_edges(
    "order_lookup",
    route_after_order_lookup,
    {
        "format_order_response": "format_order_response",
        "end": END,
    },
)

graph_builder.add_edge("format_order_response", END)
graph_builder.add_edge("policy_search", "generate_policy_response")
graph_builder.add_edge("generate_policy_response", END)
graph_builder.add_edge("human_handoff", END)

agent_graph = graph_builder.compile()