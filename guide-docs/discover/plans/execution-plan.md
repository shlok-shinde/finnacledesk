# Execution Plan - Module 3b

## Files to Change

This module changes only two files:

### 1. guard.py
**What:** Implement `refusal_for(text, asker_id)`

**Current state:** Empty function that raises NotImplementedError

**Changes:**
- Add a case-insensitive regex pattern to match staff IDs: `\b[a-z]\d{3}\b`
- Extract all staff IDs from the message text
- If any extracted ID (case-normalized) differs from the asker's ID (case-normalized), return a refusal dict
- If no other IDs found, return None

**Why this order:** The guard is simpler and has no dependencies, so it goes first.

---

### 2. agent.py
**What:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph

**Current state:** Empty function that raises NotImplementedError

**Changes:**
- Import LangGraph: StateGraph, END, and TypedDict for state
- Define AgentState TypedDict with: conversation (list), reply (str), steps (list), ai_calls (int), input_tokens/output_tokens/total_tokens (int), tool_results (list)
- Create model_step(state) that:
  - Lists tools from the MCP session
  - Calls call_model() with current conversation and tools
  - Appends the model's reply Content to conversation
  - Increments ai_calls, adds tokens, appends an ai_step
  - Stores the last result for the edge to check
- Create tool_step(state) that:
  - Calls call_tool() for each tool_call from the last model response
  - Builds tool_reply() message and appends to conversation
  - Appends tool_results and tool_steps
- Create should_continue(state) edge function that:
  - Checks if the last model response has tool_calls AND ai_calls < MAX_AI_CALLS
  - Returns "tools" if both true, END otherwise
- Build the StateGraph: START -> model -> should_continue -> (tools -> model) or END
- Compile and invoke the graph
- Extract and return reply, steps, ai_calls, tokens, tool_results from final state

**Why this order:** The agent depends on the guard being done conceptually, but they don't call each other. This order matches the execution flow (guard first, then agent).

---

## Tests to Write

No new test files needed. All tests are in the locked `tests/test_module3b.py`.

**Test approach:**
1. Run `uv run pytest tests/test_module3b.py` after each file is complete
2. After both files are done, test through ask.py with the three scenarios from success criteria
3. Run `uv run check.py` to verify the full integration

---

## What We Will NOT Do

Following the module's scope, we will not build:
- Conversation memory (passing message history to the model)
- Asking clarifying questions back to the user
- A YAML allow-list of approved question patterns
- Multi-turn conversation support
- Streaming responses
- Tool call parallelization (sequential is simpler for this module)
- Retry logic for tool failures (tool errors are passed to the model as-is)

---

## Dependencies

**External:** None. The module uses only packages already installed (langgraph 1.2.16, google-genai, mcp).

**Internal:** 
- guard.py has no dependencies within the project
- agent.py imports from model_tools.py (given, don't change it)
- Both are called by handler.py (given, don't change it)

---

## Risks and Mitigations

**Risk 1: State changes in edges**
- Problem: LangGraph ignores state modifications made in edge functions
- Mitigation: Keep edges pure (read-only checks). All state changes happen in nodes.

**Risk 2: Tool call format mismatch**
- Problem: Gemini's FunctionCall objects might not match what call_tool() expects
- Mitigation: Use the given model_tools.py helpers unchanged; they're tested in Module 3a.

**Risk 3: Conversation list mutation**
- Problem: Appending to state["conversation"] might not persist across nodes
- Mitigation: Return a new list from each node: `return {**state, "conversation": state["conversation"] + [new_item]}`

---

## Validation Strategy

After implementation:
1. Unit tests via pytest (guards individual functions)
2. Integration tests via ask.py (tests the full handler flow)
3. System check via check.py (tests server routes with TestClient)

This three-layer validation ensures both components work alone and together.
