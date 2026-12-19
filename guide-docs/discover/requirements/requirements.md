# Module 5 Requirements: Signed Approval Links

## Goal
Enable the manager to approve or reject expense claims through secure, time-limited links that cannot be forged and can only be used once, ensuring that the first decision wins even if two clicks arrive at the same moment.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string (encoded as UTF-8) using the given key, returning exactly 64 lowercase hexadecimal characters.

**Test:** The locked test `test_the_signature_is_hmac_sha256_in_hex()` verifies the output format, that different inputs produce different signatures, and that different keys produce different signatures.

### FR2: Token Creation
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**Test:** The locked test `test_a_good_link_works()` verifies the token format has four parts separated by three dots, and that it can be validated successfully.

### FR3: Token Validation - Format and Signature
`check_token(token, key, now)` validates the token format, signature, and expiry. It returns a three-tuple `(outcome, claim_id, decision)`:
- `outcome` is `"invalid"` if the format is wrong (not four dot-separated parts; claim_id not matching `EXP-\d+`; decision not `approve` or `reject`; expiry not 1-12 digits; signature not 64 hex characters) or if the signature doesn't match (compared with `hmac.compare_digest`).
- `outcome` is `"expired"` if `now >= expiry`.
- `outcome` is `"ok"` if format, signature, and expiry are all valid.
- For `"invalid"`, return empty strings for `claim_id` and `decision`.

**Test:** The locked tests `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, and `test_a_badly_formed_token_is_refused()` verify signature and format validation. The test `test_an_expired_link_is_refused()` verifies expiry checking.

### FR4: First Click Wins - Atomic Decision Recording
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still in `manager_review` status, using one guarded UPDATE statement:
```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```
The function returns `True` if the row count is 1 (this click was first), or `False` if the row count is 0 (already decided or claim doesn't exist). The function does not commit; the caller manages the transaction.

**Test:** The locked tests `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, and `test_a_claim_that_is_not_waiting_is_never_changed()` verify the "first click wins" behavior and that the function never changes a claim that isn't waiting.

## Guardrails

### G1: Timing-Safe Signature Comparison
Signatures are compared using `hmac.compare_digest()`, never with `==`, so the comparison time doesn't reveal how many characters matched. This prevents timing attacks where an attacker tries to forge a signature character by character.

**Enforcement:** The code generation plan checklist requires `hmac.compare_digest` usage, and code review will verify this before approval.

### G2: Race-Condition-Free Decision Recording
Two simultaneous clicks on different decisions (Approve and Reject) must not both succeed. The database UPDATE includes `status = 'manager_review'` in the WHERE clause, so only the first click that finds this status will change the row. The row count tells us whether this click was first; there is no separate read-then-write that could race.

**Enforcement:** The code generation plan checklist requires one guarded UPDATE with the status check in the WHERE clause, and the locked test `test_a_second_click_changes_nothing()` verifies this behavior.

### G3: No Accidental Key Exposure
The secret key is never printed, logged, or committed to version control. `data/approval.key` is already in `.gitignore`, and the finish checklist includes a grep that searches staged files for key patterns.

**Enforcement:** The module rules forbid printing or logging the key, and the finish checklist's key check must find nothing before the commit.

### G4: Transaction Discipline
`record_decision()` does not call `commit()` because `approvals.py` manages the transaction (it needs to update both the `claims` table and the `approval_requests` table atomically).

**Enforcement:** The code generation plan checklist requires that `record_decision()` doesn't commit, and code review will verify this.
