# Module 5 Execution Plan

## Goal
Fill in the four empty functions in `links.py` to implement signed approval links with HMAC-SHA256 signatures and "first click wins" concurrency control.

## Files to Change

### 1. `links.py`
**What changes:** Fill in the four function bodies: `sign()`, `make_token()`, `check_token()`, and `record_decision()`.

**Why:** These are the deliverables for Module 5. The docstrings define the contract; I'll implement them following the requirements.

**Order:** 
1. `sign()` - foundation for signatures
2. `make_token()` - uses `sign()` to create tokens
3. `check_token()` - validates tokens using `sign()` for comparison
4. `record_decision()` - atomic database UPDATE

## Tests to Run

### Module 5 Tests
`uv run pytest tests/test_module5.py` - The locked tests that verify:
- HMAC-SHA256 signature generation (hex format, different inputs/keys produce different outputs)
- Token format and validation
- Signature verification including tamper detection
- Expiry checking
- "First click wins" behavior with concurrent decisions

### Full Test Suite
`uv run pytest` - Ensures earlier modules still pass after my changes.

### Integration Tests
1. `uv run approvals.py list` - Shows waiting claims with Approve and Reject links
2. `uv run approvals.py decide "<link>"` - Records the decision, returns "Decision recorded: approved"
3. Running the same `decide` command again - Returns "Decision already recorded"

### Code Quality
`uv run check.py` - Verifies code formatting, type hints, and project conventions.

## What I Will Not Do

1. **Not changing given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` are locked.
2. **Not adding features:** No logging, no additional validation beyond the docstring requirements, no optimization.
3. **Not creating test files:** The locked tests cover the requirements. I could add extra tests in a new file, but the module doesn't require it.
4. **Not touching the key:** Never reading, printing, or logging `data/approval.key`.
5. **Not modifying transaction handling:** `record_decision()` will not commit; `approvals.py` owns the transaction.

## Work Breakdown

This is one unit of work:
- Implement four functions in `links.py` (about 40-50 lines total)
- Run tests and verify integration with `approvals.py`
- Ensure `check.py` passes
