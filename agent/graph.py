"""Step 8 - LangGraph agent (TODO, due Checkpoint 2).

Plan:
  * State: question, chat history, tool results, step count, trace.
  * Nodes: decide_tool (LLM chooses) -> run_tool -> decide_again or answer.
  * Tools: document_search, knowledge_graph_query, weather_tool, fertiliser_calculator,
    officer_request (needs confirmation before save_officer_request is called).
  * Safeguards: MAX_STEPS limit, validate tool inputs, write a trace of every run to traces/.
Read the LangGraph docs: https://github.com/langchain-ai/langgraph
"""
MAX_STEPS = 6
