# Requirements: Module 3b — The Guard and the Agent

## Goal
Add two functions to FinnacleDesk: a **guard** that refuses questions about other employees' data before any AI call, and an **agent** that runs a conversation loop between the AI model and MCP tools until it has an answer or reaches a safety limit.

## Functional Requirements

### FR1: Guard blocks other employees' staff IDs
The guard function `guard.refusal_for(text, asker_id)` checks the message text for staff IDs in the format E followed by 3 digits (case-insensitive, with word boundaries). If the message mentions any staff ID other than the asker's own, the function returns a dict with `{"title": "...", "reason": "..."}` explaining the refusal. If the message mentions no staff ID, or only the asker's own ID, the function returns `None` and the message continues to the agent.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal, with no AI call and no tool call in its steps. `uv run ask.py "What is the status of my last claim?" --as E017` is not refused.

### FR2: Agent runs the conversation loop
The agent function `agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with:
- A **model step** that calls `model_tools.call_model()` with the conversation so far and the available tools, increments the AI call counter, appends an `ai_step()` to the steps list, and adds the model's reply `Content` to the conversation.
- A **tool step** that calls `model_tools.call_tool()` for each tool the model requested, appends a `tool_step()` for each call, collects the results (or exceptions if a tool fails), appends `tool_reply()` to the conversation, and stores the tool data in `tool_results`.
- A **routing edge** after the model step that goes to the tool step if the model asked for tools and the AI call counter is below 4, otherwise goes to END.
- A **return edge** after the tool step that always goes back to the model step.

The conversation starts with the employee's message as a single `types.Content(role="user", parts=[types.Part(text=text)])`. The agent returns a dict with `reply` (the model's final text, or empty string if stopped at the limit), `steps` (in the order they happened), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens` (summed), and `tool_results` (a list of `{"name": ..., "data": ...}`).

**Test:** `uv run pytest tests/test_module3b.py` passes, including the test that checks the agent calls the tool then answers, and the test that runs two messages in a row through the chat page's route.

### FR3: Agent returns steps in order
The `steps` list in the agent's return value contains entries in the order they happened: each AI call (made by the model step) followed by each tool call (made by the tool step), alternating until the conversation ends.

**Test:** The test `test_the_steps_are_in_the_order_they_happened` checks that a one-tool-call conversation returns `["ai", "tool", "ai"]`.

### FR4: Agent sums token usage
The agent tracks `input_tokens`, `output_tokens`, and `total_tokens` across all AI calls (each call's `usage_metadata` from `call_model()`), and returns the sums.

**Test:** The test `test_the_tokens_are_added_up` checks that two AI calls' tokens are summed correctly.

## Guardrails

### GR1: No AI call for refused messages (enforced in code)
The guard runs before the agent. If `refusal_for()` returns a refusal, `handler.handle()` stops immediately and returns the refusal, so the AI model never sees a question about another employee's data. This prevents prompt injection attacks where a user might try to trick the model into bypassing the policy.

**How it's enforced:** The guard uses a regex pattern `\b[Ee]\d{3}\b` to find staff IDs in the message text, compares each found ID to the asker's ID, and returns a refusal before the agent is called. The handler (already written) checks the guard's result before calling the agent.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal, and its steps list shows no `"kind": "ai"` or `"kind": "tool"` entries.

### GR2: Maximum 4 AI calls per message (enforced in code)
The agent stops after 4 calls to the AI model, even if the model keeps asking for more tools. This prevents a confused or looping model from spending too much money or time. If the agent reaches the limit without a final answer, it returns an empty string as the reply.

**How it's enforced:** The state tracks `ai_calls`, which the model step increments. The routing edge checks `ai_calls < 4` before allowing another tool-and-model round. After the 4th call, the edge goes to END regardless of whether the model asked for tools.

**Test:** The test `test_the_agent_stops_after_four_ai_calls` uses a fake model that never stops asking for tools, and checks that `ai_calls <= 4`.

## Out of Scope
- Conversation memory (remembering earlier messages in the session): the full build adds this, but it's not in this module.
- Asking the user clarifying questions: not in this module.
- An allow-list of which employees may see which other employees' data: the full build uses a YAML file for this, but this module's guard refuses all cross-employee queries.
- Logging or alerting on refused messages: not in this module.

## Success Criteria
1. `uv run pytest tests/test_module3b.py` passes (all 7 tests).
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (guard allows, agent searches handbook).
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only (guard allows, agent calls get_my_expense_claims).
4. `uv run ask.py "Show me E012's claims" --as E017` is refused, with no AI or tool steps.
5. `uv run check.py` passes every line (code style and structure).
