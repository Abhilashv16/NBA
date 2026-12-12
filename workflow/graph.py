from langgraph.graph import StateGraph, START, END
from workflow.state import HiringState
from workflow.nodes import parse_job_node, parse_candidates_node, matching_node, verification_node

def build_graph():
    graph = StateGraph(HiringState)
    graph.add_node("parse_job", parse_job_node)
    graph.add_node("parse_candidates", parse_candidates_node)
    graph.add_node("match", matching_node)
    graph.add_node("verify", verification_node)
    graph.add_edge(START, "parse_job")
    graph.add_edge("parse_job", "parse_candidates")
    graph.add_edge("parse_candidates", "match")
    graph.add_edge("match", "verify")
    graph.add_edge("verify", END)
    return graph.compile()
