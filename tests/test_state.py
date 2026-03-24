from agent.state import AgentState

def test_agent_state_fields():
    state: AgentState = {
        "messages": [],
        "question": "How many customers?",
        "sql_query": "",
        "sql_error": "",
        "sql_result": None,
        "retry_count": 0,
        "out_of_scope": False,
        "answer": "",
    }
    assert state["question"] == "How many customers?"
    assert state["retry_count"] == 0
    assert state["sql_error"] == ""
    assert state["sql_result"] is None
    assert state["out_of_scope"] is False
