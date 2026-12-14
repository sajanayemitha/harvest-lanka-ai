# Agent (LangGraph) - design notes

Owner: Wathsala | Branch: `wathsala-agent`

## What this part does
A LangGraph agent that answers a farmer question by choosing one of five tools,
stops after a fixed number of steps, and writes a JSON trace of every run.

## State (planned)
- `question` - the current user question
- `chat_history` - earlier turns, used for follow-ups
- `step_count` - incremented at each node, checked against `MAX_STEPS`
- `tool_results` - output of each tool call
- `trace` - list of events, written to `traces/` at the end of a run

## Tools
| Tool | Source | Status |
|---|---|---|
| document search | retrieval/ (Yemitha) | waiting |
| knowledge graph query | knowledge_graph/ (Sansitha) | stub for now |
| weather | agent/tools.py (Open-Meteo) | exists |
| fertiliser calculator | agent/tools.py | exists |
| field officer request | agent/tools.py | exists, needs confirmation step |

## Rules
- The LLM picks a tool by returning JSON: `{"tool": "...", "args": {...}}`.
- Arguments are validated before the tool runs.
- The graph stops at `MAX_STEPS` so it cannot loop forever.
- `save_officer_request(draft, confirmed=True)` is called only after the user confirms.

## Notes
- `traces/` is in .gitignore (line 240), so the folder is created at runtime, not committed.
- On Windows, run tests with `$env:PYTHONUTF8=1` until test_ingestion.py uses
  `write_text(..., encoding="utf-8")`.
