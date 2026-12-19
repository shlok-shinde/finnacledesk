# Module 5 Code Generation Plan

## Implementation Steps

### Step 1: Import required modules at the top of `links.py`
- [x] Add `import hmac` for HMAC signature generation
- [x] Add `import hashlib` for the SHA256 hash algorithm
- [x] Add `import re` for regex pattern matching in token validation

**Why:** These are the standard library modules needed for HMAC-SHA256 signatures (FR1) and token format validation (FR3).

---

### Step 2: Implement `sign()` function
- [x] Encode the payload string as UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hex digest in lowercase (`.hexdigest()` returns lowercase by default)

**Why:** FR1 requires HMAC-SHA256 signature returning 64 lowercase hex characters. The docstring specifies UTF-8 encoding for the payload.

---

### Step 3: Implement `make_token()` function
- [x] Join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with this payload and the key
- [x] Return `f"{payload}.{signature}"`

**Why:** FR2 specifies the token format as `claim_id.decision.expires_at.signature`, where signature is sign() of the first three parts.

---

### Step 4: Implement `check_token()` function - Part A: Format validation
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id matches regex `^EXP-\d+$`; if not, return invalid
- [x] Validate decision is exactly `"approve"` or `"reject"`; if not, return invalid
- [x] Validate expiry_str is 1-12 digits using regex `^\d{1,12}$`; if not, return invalid
- [x] Validate provided_sig is exactly 64 hex characters using regex `^[0-9a-f]{64}$`; if not, return invalid

**Why:** FR3 requires format validation before signature checking. The TOKEN_PATTERN in `approvals.py` shows the exact format expected.

---

### Step 5: Implement `check_token()` function - Part B: Signature verification
- [x] Compute the payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected_sig, provided_sig)` (NOT `==`)
- [x] If signatures don't match, return `("invalid", "", "")`

**Why:** G1 (guardrail) requires `hmac.compare_digest` for constant-time comparison to prevent timing attacks.

---

### Step 6: Implement `check_token()` function - Part C: Expiry checking
- [x] Convert expiry_str to int: `expiry = int(expiry_str)`
- [x] If `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

**Why:** FR3 requires expiry checking where the boundary moment (`now == expiry`) counts as expired.

---

### Step 7: Implement `record_decision()` function
- [x] Execute UPDATE with WHERE clause checking status: 
  ```python
  cursor = conn.execute(
      "UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'",
      (new_status, claim_id)
  )
  ```
- [x] Get row count: `rowcount = cursor.rowcount`
- [x] Return `rowcount == 1` (True if first click, False if already decided or claim doesn't exist)
- [x] Do NOT call `conn.commit()`

**Why:** FR4 requires one guarded UPDATE with the status check in the WHERE clause. G2 (guardrail) explains this prevents race conditions. G4 (guardrail) requires no commit because `approvals.py` manages the transaction.

---

### Step 8: Run the locked tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass
- [x] If any fail, debug and fix before proceeding

**Why:** The locked tests verify all functional requirements.

---

### Step 9: Run the full test suite
- [x] Run `uv run pytest`
- [x] Verify all earlier module tests still pass
- [x] If any fail, check for unintended side effects

**Why:** Regression testing to ensure my changes don't break earlier modules.

---

### Step 10: Run integration tests with `approvals.py`
- [x] Run `uv run approvals.py list` to check if there's a waiting claim (Sneha's RC-10)
- [x] If no waiting claim exists, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Capture the Approve link from the list output
- [x] Run `uv run approvals.py decide "<approve-link>"` and verify output is "Decision recorded: approved"
- [x] Run the same decide command again and verify output is "Decision already recorded"

**Why:** Integration testing verifies the functions work correctly when called by `approvals.py`.

---

### Step 11: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any formatting or convention issues

**Why:** Module requirement to pass `check.py`.

---

## Verification Criteria

After completing all steps, verify:
1. All locked tests in `test_module5.py` pass
2. Full test suite passes (all earlier modules still work)
3. `approvals.py list` shows links, `decide` records decision once
4. `check.py` passes all checks
5. Only `links.py` was modified (verify with `git status`)
