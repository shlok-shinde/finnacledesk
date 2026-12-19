# Requirements Verification Questions - Module 3b

## Q1: Staff ID Pattern Matching

The guard must refuse messages naming another employee's staff ID. Should it match staff IDs:

A. Only when standalone with word boundaries (e.g., "E012" but not "E0123" or "XE012")  
B. Anywhere in the text, even inside other text (e.g., also in "XE012Y")  
C. Only when followed by common possession markers like "'s" or "s claims"  
D. Other (please describe)

**Recommended:** A - Word boundaries are the standard way to match identifiers, preventing false positives like "E0123".

[Answer]: A

---

## Q2: Case Sensitivity in Staff IDs

The tests show both "E012" and "e012" should be caught. Should the guard:

A. Convert the entire message to uppercase before matching  
B. Use a case-insensitive regex pattern  
C. Check for both uppercase and lowercase versions separately  
D. Other (please describe)

**Recommended:** B - A case-insensitive regex is cleaner and more maintainable than separate checks.

[Answer]: B

---

## Q3: LangGraph State Structure

The agent must track AI calls, tokens, steps, tool results, and the conversation. Should the state TypedDict include:

A. All fields from the start: conversation, reply, steps, ai_calls, tokens, tool_results  
B. Only conversation at the start, with other fields added by nodes  
C. Separate tracking dicts for metrics vs. conversation  
D. Other (please describe)

**Recommended:** A - Defining all fields upfront makes the state contract clear and prevents runtime surprises.

[Answer]: A

---

## Q4: LangGraph Edge Routing Logic

After the model step, the edge must decide: go to tools, or end. The routing should check:

A. Only whether tool_calls exist in the last AI response  
B. Tool_calls exist AND ai_calls < MAX_AI_CALLS  
C. Tool_calls exist OR ai_calls >= MAX_AI_CALLS  
D. Other (please describe)

**Recommended:** B - Both conditions must be true to continue: the model asked for tools AND we haven't hit the limit.

[Answer]: B

---

## Q5: Tool Step Behavior

When the model asks for multiple tools in one call, should the tool step:

A. Call all tools in sequence and return all results together  
B. Call only the first tool and ignore the rest  
C. Call all tools in parallel (using asyncio.gather)  
D. Other (please describe)

**Recommended:** A - Sequential calls are simpler for this module's scope and match the test's expectations of one tool at a time.

[Answer]: A

---

## Q6: Refusal Message Content

When the guard refuses a message about another employee's ID, the refusal should say:

A. "You can only view your own expense claims" (generic, doesn't mention the ID)  
B. "You cannot view E012's claims" (names the specific ID they asked about)  
C. "Access denied for privacy reasons" (vague)  
D. Other (please describe)

**Recommended:** A - Generic is clearer for the user and doesn't require parsing which ID they asked about.

[Answer]: A

---

## Assumptions

1. **No partial staff IDs:** The guard only looks for the full format (letter + 3 digits), not partial patterns like "E01".

2. **Tool errors don't stop the agent:** If a tool call fails, the error is passed back to the model as a function response, and the agent continues (the model can try again or give up).

3. **Empty tool arguments:** The test's FakeModel calls `get_my_expense_claims` with empty args `{}`. This matches how the real tool works (it reads the asker from `_meta`, not from arguments).

4. **Steps append in order:** Each node appends its step to the state's steps list as it runs, so they naturally appear in execution order.

5. **Final reply extraction:** The agent returns the last model response's text as the reply, even if empty when the limit is hit.

6. **No conversation memory:** This module doesn't send message history to the model (that's Module 4), so each message is independent.
