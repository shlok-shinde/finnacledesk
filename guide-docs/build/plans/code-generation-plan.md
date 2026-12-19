# Code Generation Plan - Module 3b

## Step 1: Implement guard.py
- [x] Import `re` for regex pattern matching
- [x] Define the staff ID pattern: `\b[a-z]\d{3}\b` with case-insensitive flag
- [x] Extract all staff IDs from the message text
- [x] Normalize asker_id and extracted IDs to uppercase for comparison
- [x] If any extracted ID differs from asker_id, return refusal dict with title and reason
- [x] If no other IDs found, return None
- [x] Test with: `uv run pytest tests/test_module3b.py -k guard`

## Step 2: Implement agent.py - Imports and State
- [x] Import TypedDict from typing
- [x] Import StateGraph, END from langgraph.graph
- [x] Import model_tools functions (list_tools, call_model, call_tool, tool_reply, ai_step, tool_step)
- [x] Import types from google.genai
- [x] Import time for tool timing
- [x] Define AgentState TypedDict with all required fields

## Step 3: Implement agent.py - Model Step
- [x] Define async model_step(state) function
- [x] Get tools list from session using list_tools()
- [x] Call call_model() with conversation and tools
- [x] Append model's Content to conversation
- [x] Increment ai_calls and sum tokens
- [x] Append ai_step to steps list
- [x] Store last_model_result in state
- [x] Return updated state dict

## Step 4: Implement agent.py - Tool Step
- [x] Define async tool_step(state) function
- [x] Extract tool_calls from last_model_result
- [x] Loop through each tool call:
  - [x] Time the tool call
  - [x] Call call_tool() with session, name, args, asker_id
  - [x] Append to tool_results list
  - [x] Append tool_step to steps list
- [x] Build tool_reply() message from calls and results
- [x] Append tool_reply to conversation
- [x] Return updated state dict

## Step 5: Implement agent.py - Routing Edge
- [x] Define should_continue(state) function (not async, just reads state)
- [x] Check if last_model_result has tool_calls
- [x] Check if ai_calls < MAX_AI_CALLS
- [x] Return "tools" if both true, END otherwise

## Step 6: Implement agent.py - Graph Assembly
- [x] Create StateGraph(AgentState)
- [x] Add "model" node with model_step
- [x] Add "tools" node with tool_step
- [x] Add conditional edge from "model" using should_continue
- [x] Set "model" as entry point
- [x] Compile the graph

## Step 7: Implement agent.py - Main Function
- [x] In answer() function, initialize state with user message
- [x] Pass session to nodes via config (or closure)
- [x] Invoke the graph with initial state
- [x] Extract reply, steps, tokens, tool_results from final state
- [x] Return dict with all required fields

## Step 8: Testing
- [x] Run `uv run pytest tests/test_module3b.py` (all tests)
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Run `uv run check.py`
