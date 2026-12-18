# Module 3a execution plan

## Files to change

1. **`finnacle_mcp_server/server.py`** (modify): add `get_my_expense_claims` tool (about 40 lines: empty Pydantic model, @mcp.tool() decorator, docstring for AI model, asker check, CSV read/filter/sort, JSON return).

2. **`tests/test_module3a_extra.py`** (create): three extra tests that the locked file does not cover:
   - `test_unknown_employee_gets_empty_list`: E999 (not in CSV) gets `[]`.
   - `test_logging_does_not_break_mcp`: call the tool, assert no MCP protocol error (proves logging goes to stderr, not stdout).
   - `test_empty_input_model_has_no_fields`: directly check the Pydantic model has no fields.

## Tests to run

1. **`uv run pytest tests/test_module3a.py`**: locked tests (8 tests total). All 8 must pass.
2. **`uv run pytest tests/test_module3a_extra.py`**: the 3 extra tests. All must pass.
3. **`uv run pytest`** (all tests): confirms no test file is broken (Modules 2 and 3a tests).
4. **`uv run tools_check.py --as E017`**: must list EXP-0033 (E017's one claim) and no other employee's claim.
5. **`uv run tools_check.py --as E012`**: must list EXP-0031 and EXP-0027 (E012's two claims, newest first) and no other employee's claim.
6. **`uv run check.py`**: all checks must print `PASS`.

## What we will not do (out of scope for Module 3a)

- The agent that decides when to call this tool (Module 3b).
- Filtering claims by status or date range (the tool returns all of the asker's claims).
- Pagination (all claims are returned in one response; the CSV has only 6 total).
- Writing new claims or updating claim status (this tool is read-only).

## Work estimate

- Code: 40 lines for the tool (Pydantic model, decorator, docstring, asker check, CSV logic), 60 lines for 3 extra tests. About 15 minutes.
- Test run: 10 minutes (MCP server starts fresh for each test, tools_check calls take a few seconds each).
- check.py: 5 minutes.
- Total: about 30 minutes of focused work.
