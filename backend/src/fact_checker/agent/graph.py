from langgraph.graph import END, StateGraph

from fact_checker.agent.nodes import extract_claims, fan_out_claims, process_single_claim
from fact_checker.agent.state import SingleClaimState, VerificationState


def build_graph():
    """Build and compile the fact-checking LangGraph."""
    graph = StateGraph(VerificationState)

    # Add nodes
    graph.add_node("extract_claims", extract_claims)
    graph.add_node("process_single_claim", process_single_claim)

    # Set entry point
    graph.set_entry_point("extract_claims")

    # Fan-out: after extracting claims, process each one in parallel
    graph.add_conditional_edges("extract_claims", fan_out_claims, ["process_single_claim"])

    # Each claim verification goes to END
    graph.add_edge("process_single_claim", END)

    return graph.compile()


# Pre-compiled graph instance
verification_graph = build_graph()
