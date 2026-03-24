from dotenv import load_dotenv
load_dotenv()

from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.config import get_stream_writer

from agent.state import AgentState
from agent.prompts import load_prompt

_SCHEMA: str | None = None
_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", streaming=True)


def _get_schema() -> str:
    global _SCHEMA
    if _SCHEMA is None:
        schema_path = Path(__file__).parent.parent.parent / "data" / "schema.md"
        if not schema_path.exists():
            raise FileNotFoundError(f"Schema file not found: {schema_path}")
        _SCHEMA = schema_path.read_text()
    return _SCHEMA


def sql_agent_node(state: AgentState) -> dict:
    writer = get_stream_writer()
    writer("[SQL Agent] Generating query...\n")

    system_prompt = load_prompt("sql_agent", schema=_get_schema())
    human_content = state["question"]

    if state["sql_error"]:
        human_content += (
            f"\n\nPrevious query:\n{state['sql_query']}"
            f"\n\nError:\n{state['sql_error']}"
            f"\n\nPlease fix the query."
        )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_content),
    ]

    sql_query = ""
    for chunk in _llm.stream(messages):
        token = chunk.content
        writer(token)
        sql_query += token

    writer("\n")
    return {"sql_query": sql_query.strip()}
