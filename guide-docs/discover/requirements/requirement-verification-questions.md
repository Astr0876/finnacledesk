# Requirement Verification Questions: Module 3b

Before writing the requirements, I need clarity on a few design choices:

## Question 1: Staff ID detection pattern
The task mentions "E012 or e012" as examples. Should the guard:
- **A. Match exactly E followed by 3 digits (case-insensitive)** — rejects "E012", "e012", "E001" but allows "E12" or "E1234"
- B. Match E followed by any digits — rejects "E012", "E12", "E1234" (broader)
- C. Match common variations like "E-012" or "E 012" too
- D. Other (please describe)

**Recommended: A** — The test examples and task description use the pattern E + 3 digits, and `employees.csv` likely follows that format.

[Answer]: A

---

## Question 2: What counts as "naming" a staff ID?
If the asker's ID is E017 and the message says "Compare my claims with E012's", should this:
- **A. Be refused** — any mention of another staff ID is blocked, regardless of context
- B. Be allowed if the message also asks about the asker's own data
- C. Only refuse direct queries like "Show me E012's claims" but allow analytical comparisons
- D. Other (please describe)

**Recommended: A** — The guardrail's purpose is to prevent any access to other employees' data before the AI call, so any mention should be caught.

[Answer]: A

---

## Question 3: Maximum AI calls enforcement
When the agent reaches 4 AI calls without a final answer, should it:
- **A. Return an empty reply ("")** — matches the docstring's note
- B. Return a fallback message like "I couldn't complete this request within the allowed steps"
- C. Return whatever partial text the model gave on the 4th call
- D. Other (please describe)

**Recommended: A** — The test checks that `ai_calls <= 4`, and the docstring says `reply: the model's final text ("" if it stopped at the limit without one)`.

[Answer]: A

---

## Question 4: State structure for the agent
The agent's state dict should track:
- **A. Conversation (list of Content), ai_calls counter, steps list, tool_results list, tokens** — everything needed for the return value
- B. Only conversation and ai_calls, computing the rest at the end
- C. Add a "stop_reason" field to distinguish between normal completion and limit reached
- D. Other (please describe)

**Recommended: A** — The return dict needs `steps`, `tool_results`, and token counts, so tracking them in state makes the final assembly straightforward.

[Answer]: A

---

## Question 5: LangGraph routing decision
After the model step, the edge should route to:
- **A. Tool step if tool_calls exist AND ai_calls < 4; otherwise END** — enforces the limit and handles both answer and tool request cases
- B. Tool step if tool_calls exist (ignore the limit in routing, enforce it in the model step)
- C. Create separate END nodes for "completed" vs "limit reached"
- D. Other (please describe)

**Recommended: A** — The routing edge checks both conditions (tool calls present and under the limit), making the flow explicit.

[Answer]: A

---

## Question 6: Error handling for tool calls
If `call_tool()` raises an error (e.g., the MCP server fails), should the agent:
- **A. Catch the error, include it in tool_results as an Exception, and let the model see it** — allows the model to respond to the failure
- B. Stop immediately and return an error response
- C. Retry the tool call once before failing
- D. Other (please describe)

**Recommended: A** — The test helper `tool_step()` already handles Exception results, suggesting tool errors should be passed to the model for a graceful response.

[Answer]: A

---

## Assumptions
1. The guard only checks the message text, not any conversation history (which doesn't exist yet in this module).
2. The staff ID pattern is case-insensitive with word boundaries (so "E012" in "Show me E012's claims" is caught, but "MODEL012" is not).
3. The agent uses `model_tools.list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, and `tool_step()` exactly as provided.
4. LangGraph's `StateGraph` runs steps (nodes) and uses a routing function (conditional edge) to decide the next node or END.
5. All token counts and tool results are summed/collected across the entire conversation loop.
