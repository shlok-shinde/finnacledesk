# Module 3a code generation plan

Each step has a checkbox. I'll tick it in the same turn as I complete the step.

## Step 1: Create empty Pydantic input model in `finnacle_mcp_server/server.py`

- [x] 1.1. Add `class GetMyExpenseClaimsInput(BaseModel):` with no fields (an empty class body with just `pass`).

## Step 2: Add `get_my_expense_claims` tool function in `finnacle_mcp_server/server.py`

- [x] 2.1. Add `@mcp.tool()` decorator above the function.
- [x] 2.2. Define function signature: `def get_my_expense_claims(ctx: Context) -> str:` (only `ctx` parameter).
- [x] 2.3. Write docstring (description for AI model):
  - [x] 2.3.1. First line: "Returns your expense claims (the claims of the employee who is asking), newest first."
  - [x] 2.3.2. State it takes no input.
  - [x] 2.3.3. List fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD).
- [x] 2.4. Read asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`.
- [x] 2.5. If `asker_id is None`, raise `ValueError("This tool requires an asker ID in the request metadata")`.
- [x] 2.6. Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`.

## Step 3: Read and filter CSV in `get_my_expense_claims`

- [x] 3.1. Import `csv` and `Path` at the top of the file.
- [x] 3.2. Build path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`.
- [x] 3.3. Open with `open(csv_path, "r", encoding="utf-8")` and `csv.DictReader`.
- [x] 3.4. Filter rows: `claims = [row for row in reader if row["employee_id"] == asker_id]`.
- [x] 3.5. Sort by `submitted_on` descending: `claims.sort(key=lambda c: c["submitted_on"], reverse=True)`.

## Step 4: Return JSON in `get_my_expense_claims`

- [x] 4.1. Convert to JSON: `return json.dumps(claims, ensure_ascii=False)`.

## Step 5: Create `tests/test_module3a_extra.py`

- [x] 5.1. Add imports: `pytest`, `mcp_runtime`, `finnacle_mcp_server.server`.
- [x] 5.2. Write `test_unknown_employee_gets_empty_list`:
  - [x] 5.2.1. Call `run_with_mcp(lambda session: call_tool(session, "get_my_expense_claims", {}, "E999"))`.
  - [x] 5.2.2. Assert result is `[]`.
- [x] 5.3. Write `test_logging_does_not_break_mcp`:
  - [x] 5.3.1. Call the tool for E017.
  - [x] 5.3.2. Assert result is a list with one claim (proves MCP protocol still works, so logging went to stderr).
- [x] 5.4. Write `test_empty_input_model_has_no_fields`:
  - [x] 5.4.1. Import `GetMyExpenseClaimsInput` from `finnacle_mcp_server.server`.
  - [x] 5.4.2. Create an instance: `GetMyExpenseClaimsInput()`.
  - [x] 5.4.3. Assert `GetMyExpenseClaimsInput.model_fields == {}`.

## Step 6: Run all tests and verify success criteria

- [x] 6.1. Run `uv run pytest tests/test_module3a.py` and confirm all 8 passed.
- [x] 6.2. Run `uv run pytest tests/test_module3a_extra.py` and confirm all 3 passed.
- [x] 6.3. Run `uv run pytest` (all tests) and confirm all passed.
- [x] 6.4. Run `uv run tools_check.py --as E017` and confirm it lists EXP-0033 (and no other employee's claim).
- [x] 6.5. Run `uv run tools_check.py --as E012` and confirm it lists EXP-0031 and EXP-0027 (E012's claims, newest first).
- [x] 6.6. Run `uv run check.py` and confirm all checks print `PASS`.

## Step 7: Write test report

- [x] 7.1. Create `guide-docs/build/test-report.md` with the real output from each test run, quoted exactly, and a summary table.
