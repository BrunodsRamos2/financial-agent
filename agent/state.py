from typing import Any
from typing_extensions import TypedDict


class AgentState(TypedDict):
    messages: list          # conversation history
    question: str           # current user question
    sql_query: str          # generated SQL query
    sql_error: str          # last executor error (fed back to sql_agent on retry)
    sql_result: Any         # query result rows
    retry_count: int        # current retry attempt (0 = not yet tried)
    out_of_scope: bool      # True when supervisor routes directly to answer_agent
    answer: str             # final natural language answer
