import sqlite3
from pathlib import Path
from langgraph.config import get_stream_writer

from agent.state import AgentState

DB_PATH = Path(__file__).parent.parent.parent / "data" / "billing.db"
MAX_RETRIES = 3


def executor_node(state: AgentState) -> dict:
    writer = get_stream_writer()
    attempt = state["retry_count"] + 1
    writer(f"[Executor] Running query (attempt {attempt}/{MAX_RETRIES})...\n")

    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(state["sql_query"])
            rows = [dict(row) for row in cursor.fetchall()]
        return {
            "sql_result": rows,
            "sql_error": "",
            "retry_count": 0,
        }
    except Exception as e:
        return {
            "sql_result": None,
            "sql_error": str(e),
            "retry_count": attempt,
        }
