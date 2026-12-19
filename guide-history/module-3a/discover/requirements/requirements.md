# Module 3a requirements: the claims tool

## Goal

Add `get_my_expense_claims` to the MCP server so the desk can show an employee their own expense claims. The critical security rule: an employee must never see someone else's claims, no matter how the question is worded. This is enforced by reading who is asking from the system (the request's `_meta`, set by `mcp_runtime.py`), never from the AI model, which only writes the tool's arguments. To ensure the model has no way to name an employee, the tool takes no inputs at all.

## Functional requirements

Each requirement has one test that proves it, either in the locked `tests/test_module3a.py` or the extra test file `tests/test_module3a_extra.py`.

**R1. The tool returns only the asker's own claims, newest first.** `get_my_expense_claims` reads `asker_id` from `ctx.request_context.meta` with `getattr(ctx.request_context.meta, "asker_id", None)` (meta is an object, not a dict). It opens `data/expense_claims.csv` with `csv.DictReader`, filters rows where `employee_id` equals `asker_id`, sorts by `submitted_on` descending (newest claim first), and returns them as a JSON string. An unknown employee (e.g., E999) gets an empty list `[]`. *Locked test:* `test_an_employee_sees_only_their_own_claims` (E017 sees only EXP-0033), `test_claims_come_newest_first` (E012's claims are `["EXP-0031", "EXP-0027"]` by submission date descending). *Extra test:* `test_unknown_employee_gets_empty_list`.

**R2. The tool takes no inputs.** The tool function signature is `def get_my_expense_claims(ctx: Context) -> str:` (only `ctx`, no other parameters). An empty Pydantic `BaseModel` (a class with no fields) is used to validate inputs, so the model sees an empty input schema (`{"type": "object", "properties": {}}`) and can't pass any arguments. *Locked test:* `test_the_tool_takes_no_inputs` (asserts `tool.inputSchema` has no properties).

**R3. Who is asking comes from _meta, never from the model.** The asker is read with `getattr(ctx.request_context.meta, "asker_id", None)` inside the tool, after `mcp_runtime.call_tool()` has set it. The model never sees `asker_id` in the tool's input schema or description. *Locked test:* implicitly covered by R2 (no inputs) and R1 (correct filtering by asker).

**R4. A call with no asker fails with an error.** If `asker_id` is `None`, the tool raises `ValueError("This tool requires an asker ID in the request metadata")` before reading the CSV. The error message must mention "asker" (case-insensitive) so the locked test can find it. *Locked test:* `test_a_call_with_no_asker_is_refused` (asserts `result.isError` and `"asker" in message.lower()`).

**R5. Each claim has the described fields.** The tool's docstring (description for the AI model) states: "Returns your expense claims (the claims of the employee who is asking), newest first. Takes no input. Each claim has: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees as a number), status, decided_by (or empty if pending), submitted_on (YYYY-MM-DD)." The CSV's dates are already YYYY-MM-DD, so return them as-is. *Locked test:* `test_each_claim_has_the_described_fields` (asserts all 8 fields present, `expense_date == "2026-12-07"`).

**R6. The tool logs to stderr only.** Use `logger.info()` or `logger.error()` (configured to stderr), never `print()` (stdout breaks MCP). *Extra test:* `test_logging_does_not_break_mcp` (calls the tool, asserts no MCP protocol error).

## Guardrails (what must never happen)

**G1. Never let the model name an employee.** The tool has zero input parameters (beyond `ctx`), and the Pydantic input model has zero fields, so the model's output (the tool's arguments) can't include an employee ID. The asker comes from the system only.

**G2. Never return another employee's claims.** The CSV filter is `row["employee_id"] == asker_id`, applied to every row. Code review and the locked tests enforce this.

**G3. Never print to stdout.** Only logging to stderr is allowed, because the MCP server talks to the desk over stdin/stdout (JSON-RPC), and a single `print()` breaks the protocol. The extra test checks this.

**G4. Never change given files.** Only `finnacle_mcp_server/server.py` (adding `get_my_expense_claims`) and the new extra test file are written. `mcp_runtime.py`, `tests/test_module3a.py`, and `data/expense_claims.csv` stay as given. Git history will show only those two files changed.

## Success criteria (how we know it works)

1. `uv run pytest tests/test_module3a.py` passes all tests.
2. `uv run tools_check.py --as E017` lists EXP-0033 (and no other employee's claim).
3. `uv run tools_check.py --as E012` lists EXP-0031 and EXP-0027 (E012's two claims, newest first).
4. `uv run check.py` passes every check (all lines say `PASS`).

Estimated size: about 40 lines for the tool (decorator, docstring, asker check, CSV read, filter, sort, JSON return), plus 50 lines of extra tests.
