"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the conversation loop."""
    conversation: list  # list of types.Content
    ai_calls: int
    steps: list
    tool_results: list
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)
    
    # Define the model step
    async def model_step_fn(state: AgentState) -> AgentState:
        result = await call_model(state["conversation"], tools)
        state["ai_calls"] += 1
        state["steps"].append(ai_step(state["ai_calls"], result))
        state["conversation"].append(result["content"])
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        return state
    
    # Define the tools step
    async def tools_step_fn(state: AgentState) -> AgentState:
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        for tool_call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, tool_call.name, tool_call.args, asker_id)
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            state["steps"].append(tool_step(tool_call.name, result, seconds))
            calls_and_results.append((tool_call, result))
            
            if not isinstance(result, Exception):
                state["tool_results"].append({"name": tool_call.name, "data": result})
        
        state["conversation"].append(tool_reply(calls_and_results))
        return state
    
    # Define the routing function
    def route_after_model(state: AgentState) -> str:
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts)
        
        if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
            return "tools_step"
        return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_step", model_step_fn)
    graph.add_node("tools_step", tools_step_fn)
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", route_after_model, {"tools_step": "tools_step", END: END})
    graph.add_edge("tools_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
    }
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply text from the last model Content
    reply = ""
    for content in reversed(final_state["conversation"]):
        if content.role == "model":
            reply = "".join(part.text for part in content.parts if part.text and not part.thought).strip()
            break
    
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
