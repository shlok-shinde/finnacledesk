# G.U.I.D.E. state - Module 3a

Module: 3a - the claims tool (`get_my_expense_claims` in `finnacle_mcp_server/server.py`).
Deliverable: add one MCP tool that returns an employee's own expense claims, with the asker from _meta.

## Stage

- [x] Start (2026-12-18T10:48:21Z): read given files, locked tests, checklist, MCP server pattern; Modules 1 and 2 complete.
- [x] Requirements questions: written (2026-12-18T10:48:21Z); student said "done. answered" (2026-12-18T10:51:23Z), assuming all A.
- [x] Requirements: `requirements.md` written (2026-12-18T10:51:23Z); approved (2026-12-18T10:52:48Z).
- [x] User stories: not requested by the module prompt; skipped.
- [x] Execution plan: written (2026-12-18T10:57:09Z); approved (2026-12-18T10:58:44Z).
- [x] Code generation plan: written (2026-12-18T10:57:58Z); approved (2026-12-18T11:00:15Z).
- [x] Code and test run: done (2026-12-18T11:11:15Z). All 24 checkboxes ticked; 10 tests passed (7 locked + 3 extra); tools_check.py verified for E017 and E012; check.py 8/8 PASS; test report written.
- [ ] Finish: audit entry, state update, key check on staged files; commit when student asks.

## Notes

- Module 1 is complete (committed 2026-12-18T08:07:26Z, "Module 1: the Gemini call").
- Module 2 is complete (committed 2026-12-18T10:28:01Z, "Module 2: answers from the handbook").
- Locked: `tests/test_module3a.py`, and all given files (`mcp_runtime.py`, `data/expense_claims.csv`, `data/employees.csv`).
- The MCP server uses FastMCP. Pattern: `search_handbook` shows how a tool is declared with @mcp.tool(), how the description is written (for the AI model), how inputs are validated (Pydantic model + Annotated Field), and how the asker is read with `getattr(ctx.request_context.meta, "asker_id", None)`.
- Locked dependency versions from `pyproject.toml`: mcp 1.30.0 (as pinned in the brief).
