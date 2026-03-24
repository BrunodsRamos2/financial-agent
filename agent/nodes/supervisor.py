from dotenv import load_dotenv
load_dotenv()

from typing import Literal
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.tools import tool
from langgraph.config import get_stream_writer
from langgraph.types import Command

from agent.state import AgentState
from agent.prompts import load_prompt


@tool
def route_to_sql_agent():
    """Route the question to the SQL generation agent to query the billing database."""


@tool
def route_to_answer_agent():
    """Route directly to the answer agent — for greetings or questions unrelated to billing data."""


_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash").bind_tools(
    [route_to_sql_agent, route_to_answer_agent]
)


def supervisor_node(state: AgentState) -> Command[Literal["sql_agent", "answer_agent"]]:
    writer = get_stream_writer()
    writer("[Supervisor] Routing...\n")

    system_prompt = load_prompt("supervisor")
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=state["question"]),
    ]

    response = _llm.invoke(messages)

    if response.tool_calls and response.tool_calls[0]["name"] == "route_to_sql_agent":
        writer("[Supervisor] → sql_agent\n")
        return Command(update={"out_of_scope": False}, goto="sql_agent")

    writer("[Supervisor] → answer_agent (out-of-scope)\n")
    return Command(
        update={"out_of_scope": True, "sql_result": None, "sql_error": ""},
        goto="answer_agent",
    )
