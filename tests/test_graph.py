from agent.graph import build_graph, MAX_RETRIES
from agent.state import AgentState

def test_graph_compiles():
    graph = build_graph()
    assert graph is not None

def test_graph_has_expected_nodes():
    graph = build_graph()
    node_names = set(graph.nodes.keys())
    assert "supervisor" in node_names
    assert "sql_agent" in node_names
    assert "executor" in node_names
    assert "answer_agent" in node_names

def test_route_after_executor_retries_on_error():
    from agent.graph import _route_after_executor
    state: AgentState = {
        "messages": [], "question": "", "sql_query": "",
        "sql_error": "no such table", "sql_result": None,
        "retry_count": MAX_RETRIES - 1, "out_of_scope": False, "answer": "",
    }
    assert _route_after_executor(state) == "sql_agent"

def test_route_after_executor_exhausted_goes_to_answer():
    from agent.graph import _route_after_executor
    state: AgentState = {
        "messages": [], "question": "", "sql_query": "",
        "sql_error": "no such table", "sql_result": None,
        "retry_count": MAX_RETRIES, "out_of_scope": False, "answer": "",
    }
    assert _route_after_executor(state) == "answer_agent"

def test_route_after_executor_success_goes_to_answer():
    from agent.graph import _route_after_executor
    state: AgentState = {
        "messages": [], "question": "", "sql_query": "",
        "sql_error": "", "sql_result": [{"count": 5}],
        "retry_count": 0, "out_of_scope": False, "answer": "",
    }
    assert _route_after_executor(state) == "answer_agent"

def test_route_after_executor_success_after_retry_goes_to_answer():
    from agent.graph import _route_after_executor
    state: AgentState = {
        "messages": [], "question": "", "sql_query": "",
        "sql_error": "", "sql_result": [{"total": 42}],
        "retry_count": 0, "out_of_scope": False, "answer": "",
    }
    assert _route_after_executor(state) == "answer_agent"
