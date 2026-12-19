# Module 5: Requirement Verification Questions

## Questions

### 1. How should `check_token()` handle whitespace in the token string?
The `approvals.py` file calls `.strip()` on the token before passing it to `check_token()`. Should `check_token()` also strip whitespace, or assume the caller has already done so?

**Options:**
- A. Strip whitespace inside `check_token()` for safety
- B. Assume the token is already stripped (recommended)
- C. Reject any token with leading/trailing whitespace as invalid
- D. Other (please describe)

**Recommended:** B - The contract shows `approvals.py` strips before calling, so we can rely on that.

[Answer]: B

---

### 2. What should `record_decision()` return if the claim_id doesn't exist in the database?
The WHERE clause won't match a missing claim_id, so the row count will be 0.

**Options:**
- A. Return False (same as "already decided") (recommended)
- B. Raise an exception
- C. Return a third value like None
- D. Other (please describe)

**Recommended:** A - A missing claim and an already-decided claim both mean "this click didn't record a new decision," so False fits both cases.

[Answer]: A

---

### 3. Should the signature comparison in `check_token()` be constant-time even if the token format is invalid?
If the token doesn't have the right form (wrong number of parts, bad characters in the signature field), should we still compute an HMAC and do a constant-time comparison, or can we return "invalid" immediately?

**Options:**
- A. Return "invalid" immediately if the format is wrong (recommended)
- B. Always compute HMAC and use `hmac.compare_digest` even for bad formats
- C. Compute HMAC only if format looks valid, then use constant-time comparison
- D. Other (please describe)

**Recommended:** A - Constant-time comparison protects against timing attacks on valid tokens. If the format is clearly wrong (not 64 hex characters, wrong number of dots), there's no secret to protect by hiding the comparison time.

[Answer]: A

---

## Assumptions

1. **Token format validation:** A valid token has exactly three dots, the claim_id matches the pattern `EXP-\d+`, the decision is exactly `approve` or `reject`, the expiry is 1-12 digits (as shown in the TOKEN_PATTERN regex in `approvals.py`), and the signature is exactly 64 lowercase hexadecimal characters.

2. **Expiry boundary:** A token is expired when `now >= expiry` (the boundary moment counts as expired), matching the test `test_an_expired_link_is_refused` which checks both `NOW - 1` (expired) and `NOW` (also expired).

3. **Empty string handling:** An empty token or a token with empty parts after splitting should return `("invalid", "", "")`.

4. **Case sensitivity:** The signature must be lowercase hex. The decision must be exactly `approve` or `reject` (lowercase). The claim_id format is case-sensitive as given.

5. **UTF-8 encoding:** The payload for HMAC should be encoded as UTF-8 bytes, as specified in the `sign()` docstring.
