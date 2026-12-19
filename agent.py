"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent loop."""
    conversation: list[types.Content]  # The messages exchanged with the model
    reply: str  # The model's final text answer
    steps: list[dict]  # The "What I did" lines for the chat page
    ai_calls: int  # Count of AI calls made
    input_tokens: int  # Total input tokens across all calls
    output_tokens: int  # Total output tokens across all calls
    total_tokens: int  # Total tokens across all calls
    tool_results: list[dict]  # Results from tool calls: [{"name": ..., "data": ...}]
    last_model_result: dict | None  # The most recent model response (for routing)
    session: ClientSession  # MCP session (passed through state)
    asker_id: str  # Who is asking (for tool calls)


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and available tools."""
    session = state["session"]
    
    # Get available tools from MCP
    tools = await list_tools(session)
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Append the model's reply to conversation
    conversation = state["conversation"] + [result["content"]]
    
    # Update counters
    ai_calls = state["ai_calls"] + 1
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # Add the AI step
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Update reply with the latest text
    reply = result["text"]
    
    return {
        **state,
        "conversation": conversation,
        "reply": reply,
        "steps": steps,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "last_model_result": result,
    }


async def tool_step(state: AgentState) -> AgentState:
    """Call the requested tools and return their results to the model."""
    session = state["session"]
    asker_id = state["asker_id"]
    last_result = state["last_model_result"]
    
    if not last_result or not last_result.get("tool_calls"):
        # No tools to call (shouldn't happen, but handle gracefully)
        return state
    
    tool_calls = last_result["tool_calls"]
    calls_and_results = []
    tool_results = list(state["tool_results"])  # Copy the list
    steps = list(state["steps"])  # Copy the list
    
    # Call each requested tool
    for tool_call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, tool_call.name, tool_call.args, asker_id)
            calls_and_results.append((tool_call, result))
            tool_results.append({"name": tool_call.name, "data": result})
            steps.append(make_tool_step(tool_call.name, result, time.time() - start))
        except Exception as e:
            # Tool failed; pass the error back to the model
            calls_and_results.append((tool_call, e))
            steps.append(make_tool_step(tool_call.name, e, time.time() - start))
    
    # Build the tool reply message for Gemini
    tool_message = tool_reply(calls_and_results)
    conversation = state["conversation"] + [tool_message]
    
    return {
        **state,
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
    }


def should_continue(state: AgentState) -> str:
    """Decide whether to continue calling tools or end the conversation."""
    last_result = state.get("last_model_result")
    
    # Check if the model asked for tools
    has_tool_calls = last_result and last_result.get("tool_calls")
    
    # Check if we're under the AI call limit
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    # Continue to tools if both conditions are true
    if has_tool_calls and under_limit:
        return "tools"
    else:
        return END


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
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Add edges
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Compile
    app = graph.compile()
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "last_model_result": None,
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Extract and return results
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
