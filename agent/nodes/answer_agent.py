from dotenv import load_dotenv
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.config import get_stream_writer

from agent.state import AgentState
from agent.prompts import load_prompt

_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", streaming=True)


def answer_agent_node(state: AgentState) -> dict:
    writer = get_stream_writer()
    writer("[Answer Agent] Writing response...\n")

    system_prompt = load_prompt("answer_agent")

    if state.get("out_of_scope"):
        human_content = (
            f"The user asked: {state['question']}\n\n"
            f"This question is not related to the billing database. "
            f"Politely explain what you can help with."
        )
    elif state["sql_error"] and state["retry_count"] >= 3:
        human_content = (
            f"Question: {state['question']}\n\n"
            f"The query failed after {state['retry_count']} attempts.\n"
            f"Last error: {state['sql_error']}"
        )
    else:
        human_content = (
            f"Question: {state['question']}\n\n"
            f"Query result:\n{state['sql_result']}"
        )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_content),
    ]

    answer = ""
    for chunk in _llm.stream(messages):
        token = chunk.content
        writer(token)
        answer += token

    writer("\n")
    return {
        "answer": answer.strip(),
        "messages": state["messages"] + [
            {"role": "user", "content": state["question"]},
            {"role": "assistant", "content": answer.strip()},
        ],
    }
