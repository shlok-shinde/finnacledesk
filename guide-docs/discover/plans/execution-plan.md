# Execution Plan: Module 4

## Overview

This module has one deliverable: fill in `decide_claim()` in `claim_rules.py` with the three business rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate). The function is currently a stub that raises `NotImplementedError`.

## Files to Change

### 1. `claim_rules.py` (ONLY file changed)
- **Current state:** Empty `decide_claim()` function with comprehensive docstring
- **Changes:** Implement the function body with:
  - Parse claim's expense_date string to `datetime.date`
  - Build a set of normalized (vendor, date) pairs from earlier_claims for O(1) duplicate lookup
  - Run three checks in order: FIN-001, FIN-003, FIN-008
  - Determine decision and decided_by based on which checks passed/failed
  - Return structured result with decision, decided_by, and checks list

## Files That Will NOT Change

- `claim_decision.py` - Given, already calls `decide_claim()` correctly
- `receipt_reader.py` - Given, reads receipts with Gemini
- `receipt_flow.py` - Given, handles confirm/correct/cancel flow
- `claims_store.py` - Given, database operations
- `handler.py` - Given, API route handlers
- `tests/test_module4.py` - Locked, 13 tests that verify our implementation
- Any other test files from earlier modules

## Tests to Write

No new test files. The 13 locked tests in `tests/test_module4.py` are comprehensive:
- Approval when all rules pass
- Exactly at limit passes, one rupee over goes to manager
- Different limits for different grades
- Unknown grade goes to manager
- 30 days passes, 31 days refused
- Duplicate detection with vendor normalization
- Same vendor on different date is not a duplicate
- Priority: duplicate wins over late deadline
- Checks list structure and content

If time permits after success, I could add an extra test file for additional edge cases, but the locked tests cover the requirements fully.

## Tests to Run

1. **Module 4 unit tests:** `uv run pytest tests/test_module4.py` - must pass all 13 tests
2. **All tests:** `uv run pytest` - must pass every test including earlier modules
3. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - must show "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` - must pass every line

## What This Module Will NOT Do

- Change how receipts are read (Module 3 already does this with Gemini)
- Change the confirm/correct/cancel flow (already working)
- Add new rules beyond FIN-001, FIN-003, FIN-008 (out of scope)
- Modify the desk's additional guardrails in `claim_decision.py` (AUTO-001 checks are given)
- Add a UI for viewing decision explanations (might be useful but not in this module's scope)
- Optimize for claims with thousands of earlier entries (the set-based duplicate check is already O(1) per lookup)

## Unit of Work

This is one small, focused unit of work: implement one pure Python function with three rules. Estimated time: implement function (30 min), run tests and fix issues (15 min), integration test and check.py (10 min).
