# Requirements - Module 3b: Guard and Agent

## Goal

Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent that limits AI calls to 4 per message to prevent runaway costs.

## Functional Requirements

### FR1: Guard Refuses Other Employees' IDs

**What:** The `guard.refusal_for(text, asker_id)` function examines the message text and refuses any message that mentions another employee's staff ID (format: letter + 3 digits, e.g., E012 or e012).

**Why:** Privacy. An employee should only see their own expense claims, never anyone else's.

**How it works:**
- Use a case-insensitive regex with word boundaries to match staff IDs: `\b[a-z]\d{3}\b`
- If the message contains a staff ID that is not the asker's own ID, return `{"title": "...", "reason": "..."}`
- If the message contains no staff ID, or only the asker's own ID, return `None`

**Test:** `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" from E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?" and "Show me E017's claims" from E017 pass through.

---

### FR2: Guard Runs Before Any AI Call

**What:** The handler calls the guard before calling the agent. If the guard refuses, the response has only a refusal step, no AI call and no tool call.

**Why:** Code-enforced guardrails are reliable. A prompt-based rule can be talked out of a decision; code cannot.

**How it works:**
- `handler.py` already calls `guard.refusal_for()` and returns early if it's not `None`
- The agent never sees refused messages

**Test:** `pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" from E017 and checks that `model.calls == 0` and steps contain only `["refusal"]`.

---

### FR3: Agent Loops Model and Tools

**What:** The `agent.answer(session, text, asker_id)` function implements a LangGraph StateGraph with:
- A model step that calls Gemini with available tools
- A tool step that calls each requested tool
- An edge that routes back to the model after tools, or ends after an answer or the AI call limit

**Why:** This is the standard agentic pattern: the model decides what to call, the system calls it, the model uses the result.

**How it works:**
1. Start with the user's message in the conversation
2. Model step: call Gemini with the conversation and tool list, append its reply to conversation, track the call and tokens
3. Edge: if the model asked for tools AND fewer than 4 AI calls have been made, go to tool step; otherwise end
4. Tool step: call each requested tool, build a tool_reply message, append it to conversation, go back to model step

**Test:** `pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for `get_my_expense_claims` once, then answers. It checks that the reply is correct, `ai_calls == 2`, and the tool returned EXP-0033 for E017.

---

### FR4: Agent Stops After 4 AI Calls

**What:** The agent stops after at most 4 AI calls for one message, even if the model keeps asking for tools.

**Why:** Cost control. A confused or looping model should not spend unbounded money.

**How it works:**
- The state tracks `ai_calls` (incremented in the model step)
- The routing edge checks `ai_calls < MAX_AI_CALLS` before going to tools
- When the limit is hit, the agent ends (even if the final reply is empty)

**Test:** `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` uses a fake model with `tool_turns=100` (never stops asking) and checks that `model.calls <= 4` and `result["ai_calls"] <= 4`.

---

### FR5: Steps in Execution Order

**What:** The agent returns its steps (the "What I did" lines) in the order they happened: each AI call followed by its tool calls.

**Why:** The chat page shows the steps as a timeline; they must be chronological.

**How it works:**
- Each node appends its step to the state's `steps` list as it runs
- Use `ai_step(number, result)` and `tool_step(name, result, seconds)` from model_tools.py

**Test:** `pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` checks that the kinds are `["ai", "tool", "ai"]` for a one-tool call.

---

### FR6: Return Reply, Steps, Tokens, Tool Results

**What:** The agent returns a dict with:
- `reply`: the model's final text ("" if stopped at the limit)
- `steps`: list of steps in order
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: list of `{"name": tool_name, "data": tool_data}` for each tool call

**Why:** The handler needs this structure to build the full response with citations and usage.

**How it works:**
- The model step increments `ai_calls` and adds tokens from each `result["usage_metadata"]`
- The tool step appends each tool's result to `tool_results`
- The final reply is the last model response's `text` field

**Test:** `pytest tests/test_module3b.py::test_the_tokens_are_added_up` checks that tokens sum correctly over 2 AI calls.

---

## Guardrails (Code-Enforced Rules)

### G1: Privacy Enforcement

**Rule:** An employee can never see another employee's expense claims through the help desk.

**Enforcement:** The guard refuses any message mentioning another employee's staff ID before the agent runs. This happens in `guard.refusal_for()`, before any AI call or tool call.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` proves that a refused message never reaches the model.

---

### G2: Cost Control

**Rule:** No message can trigger more than 4 AI calls, even if the model keeps asking for tools.

**Enforcement:** The agent counts AI calls and stops routing to tools when `ai_calls >= MAX_AI_CALLS`. This happens in the routing edge, which checks the state.

**Test:** `test_the_agent_stops_after_four_ai_calls` proves that the limit is respected even with a runaway model.

---

## Non-Functional Requirements

### NFR1: Use Given Helpers

The agent must use the functions provided in `model_tools.py`: `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, `tool_step()`. Don't reimplement them or call Gemini or MCP directly.

**Test:** Code review and test execution confirm this.

---

### NFR2: State Changes Only in Nodes

LangGraph ignores state changes made in edges. All state modifications (appending steps, incrementing counters, updating conversation) must happen inside the model step and tool step, not in the routing edge.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the reply is present (it would be missing if state were changed in the edge).

---

### NFR3: Use Pinned Versions

The agent uses `langgraph==1.2.16` as pinned in `pyproject.toml`. Don't upgrade or assume newer APIs.

**Test:** Code runs with the installed version; no dependency conflicts.

---

## Out of Scope

The following are not part of this module (they appear in the full build):
- Conversation memory (sending message history to the model)
- Asking clarifying questions back to the user
- A YAML allow-list of approved questions
- Multi-turn conversations

---

## Success Criteria

1. `uv run pytest tests/test_module3b.py` passes all tests
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call
5. `uv run check.py` passes every line
