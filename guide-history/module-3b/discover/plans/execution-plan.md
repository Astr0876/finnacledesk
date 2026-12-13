# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use regex `\b[Ee]\d{3}\b` to find all staff IDs in the message text
- Compare each found ID (case-insensitive) against the asker's ID
- If any found ID differs from the asker's, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Get the available tools with `model_tools.list_tools(session)`
- Define the state structure (a TypedDict): conversation (list of Content), ai_calls (int), steps (list), tool_results (list), input_tokens, output_tokens, total_tokens (all int)
- Create a LangGraph `StateGraph` with the state type
- Add a **model_step** node that:
  - Calls `model_tools.call_model(state["conversation"], tools)`
  - Increments `state["ai_calls"]`
  - Appends `model_tools.ai_step(...)` to `state["steps"]`
  - Appends the model's `content` to `state["conversation"]`
  - Adds token counts to `state["input_tokens"]`, etc.
  - Returns the updated state
- Add a **tool_step** node that:
  - Loops over the model's `tool_calls` from the last conversation Content
  - For each call, tries `model_tools.call_tool(session, name, args, asker_id)` (catching exceptions)
  - Appends `model_tools.tool_step(...)` for each call
  - Appends each result as `{"name": ..., "data": ...}` to `state["tool_results"]`
  - Appends `model_tools.tool_reply(calls_and_results)` to `state["conversation"]`
  - Returns the updated state
- Add a **routing function** that checks the last conversation Content:
  - If it has `tool_calls` and `state["ai_calls"] < MAX_AI_CALLS`, return "tool_step"
  - Otherwise return END
- Wire the graph: set "model_step" as the entry point, add a conditional edge from "model_step" using the routing function, add an edge from "tool_step" back to "model_step"
- Compile the graph and invoke it with the initial state (conversation = user's message, counters at zero)
- Extract the final reply text from the last model Content in the conversation (or "" if none)
- Return the dict with reply, steps, ai_calls, tokens, and tool_results

## Tests to Run
1. `uv run pytest tests/test_module3b.py` — all 7 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — should be refused with no AI/tool steps
5. `uv run check.py` — all checks must pass

## What We Will Not Do
- Change any other files (handler.py, model_tools.py, mcp_runtime.py are already correct)
- Modify the locked test file `tests/test_module3b.py`
- Add conversation memory or multi-turn context
- Build an allow-list for cross-employee queries
- Add retry logic for failed tool calls (errors go to the model as-is)
