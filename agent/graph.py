from typing import Literal
from langgraph.graph import StateGraph, START, END

from agent.state import AgentState
from agent.nodes.supervisor import supervisor_node
from agent.nodes.sql_agent import sql_agent_node
from agent.nodes.executor import executor_node, MAX_RETRIES
from agent.nodes.answer_agent import answer_agent_node


def _route_after_executor(state: AgentState) -> Literal["sql_agent", "answer_agent"]:
    if state["sql_error"] and state["retry_count"] < MAX_RETRIES:
        return "sql_agent"
    return "answer_agent"


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("supervisor", supervisor_node)
    graph.add_node("sql_agent", sql_agent_node)
    graph.add_node("executor", executor_node)
    graph.add_node("answer_agent", answer_agent_node)

    graph.add_edge(START, "supervisor")
    graph.add_edge("sql_agent", "executor")
    graph.add_conditional_edges(
        "executor",
        _route_after_executor,
        ["sql_agent", "answer_agent"],
    )
    graph.add_edge("answer_agent", END)

    return graph.compile()
