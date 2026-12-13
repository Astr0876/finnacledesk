# Code Generation Plan: Module 3b

# Code Generation Plan: Module 3b

## Step 1: Implement the guard function
- [x] Open `guard.py`
- [x] Import `re` at the top
- [x] In `refusal_for(text, asker_id)`:
  - Use `re.findall(r'\b[Ee]\d{3}\b', text)` to extract all staff IDs
  - Convert each found ID to uppercase for comparison
  - Convert `asker_id` to uppercase for comparison
  - If any found ID differs from the asker's ID, return `{"title": "Access denied", "reason": "You cannot view another employee's data."}`
  - Otherwise return `None`

## Step 2: Set up the agent structure
- [x] Open `agent.py`
- [x] Import necessary types from `langgraph.graph`: `StateGraph`, `START`, `END`
- [x] Import `TypedDict` from `typing`
- [x] Import `time` for timing tool calls
- [x] Import `model_tools` functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `types` from `google.genai`
- [x] Define `AgentState` as a `TypedDict` with fields:
  - `conversation`: list (will hold `types.Content` objects)
  - `ai_calls`: int
  - `steps`: list
  - `tool_results`: list
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int

## Step 3: Implement the model step
- [x] Define `async def model_step(state: AgentState, session, tools) -> AgentState:`
- [x] Call `result = await call_model(state["conversation"], tools)`
- [x] Increment `state["ai_calls"] += 1`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]` (and same for output and total)
- [x] Return the updated state

## Step 4: Implement the tools step
- [x] Define `async def tools_step(state: AgentState, session, asker_id) -> AgentState:` (note: different name from the imported `tool_step` helper)
- [x] Get the last message from `state["conversation"][-1]`
- [x] Extract `tool_calls` from it (the parts that are function_call)
- [x] Initialize `calls_and_results = []`
- [x] For each `tool_call` in `tool_calls`:
  - Record `start = time.time()`
  - Try calling `result = await call_tool(session, tool_call.name, tool_call.args, asker_id)`
  - If it raises an exception, set `result` to the exception
  - Calculate `seconds = round(time.time() - start, 2)`
  - Append `tool_step(tool_call.name, result, seconds)` to `state["steps"]` (using the imported helper)
  - Append `(tool_call, result)` to `calls_and_results`
  - If result is not an exception, append `{"name": tool_call.name, "data": result}` to `state["tool_results"]`
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return the updated state

## Step 5: Implement the routing function
- [x] Define `def route_after_model(state: AgentState) -> str:`
- [x] Get the last message from `state["conversation"][-1]`
- [x] Check if it has any parts with `function_call` (tool requests)
- [x] If it has tool calls AND `state["ai_calls"] < MAX_AI_CALLS`, return `"tools_step"`
- [x] Otherwise return `END`

## Step 6: Build and run the graph
- [x] In `answer(session, text, asker_id)`:
- [x] Get `tools = await list_tools(session)`
- [x] Create initial state with conversation containing the user's message, all counters at 0
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", lambda state: await model_step(state, session, tools))`
- [x] Add nodes: `graph.add_node("tools_step", lambda state: await tools_step(state, session, asker_id))`
- [x] Add edges: `graph.add_edge(START, "model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", route_after_model, {"tools_step": "tools_step", END: END})`
- [x] Add edge: `graph.add_edge("tools_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Extract the reply text from the last model Content in conversation (look for text parts, skip thought parts)
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results from final_state

## Step 7: Handle the async wrapper correctly
- [x] Ensure the step functions are defined as nested async functions or use functools.partial to pass session/tools/asker_id
- [x] LangGraph expects node functions to take only the state, so we need to capture session, tools, and asker_id in closures
