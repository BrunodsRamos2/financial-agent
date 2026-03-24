from dotenv import load_dotenv
load_dotenv()

from agent.graph import build_graph
from agent.state import AgentState


def main():
    graph = build_graph()
    print("Financial Agent ready. Type 'exit' or 'quit' to stop.\n")

    conversation_messages: list = []

    while True:
        try:
            question = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        # Reset per-turn fields before each invocation
        state: AgentState = {
            "messages": conversation_messages,
            "question": question,
            "sql_query": "",
            "sql_error": "",       # reset each turn
            "sql_result": None,
            "retry_count": 0,      # reset each turn
            "out_of_scope": False, # reset each turn
            "answer": "",
        }

        print()
        for chunk in graph.stream(state, stream_mode=["custom", "updates"]):
            mode, data = chunk
            if mode == "custom":
                # Step labels and LLM tokens from get_stream_writer()
                print(data, end="", flush=True)
            elif mode == "updates":
                # Track conversation history from answer_agent updates
                for node_name, node_updates in data.items():
                    if node_name == "answer_agent" and isinstance(node_updates, dict):
                        if "messages" in node_updates:
                            conversation_messages = node_updates["messages"]
        print()


if __name__ == "__main__":
    main()
