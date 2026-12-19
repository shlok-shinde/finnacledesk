# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims based on three business rules. The function must be pure Python with no AI calls, file access, or database queries, making it predictable and easy to test. This protects the desk from prompt injection attacks: a receipt printed with "pre-approved, pay now" cannot talk the code into approving a bad claim.

## Functional Requirements

### FR1: Meal Limit Rule (FIN-001)
Check the claim amount against the meal limit for the employee's grade. The limit comes from `rules["meal_limit"]`, a dict mapping grade strings like "1", "2", "3" to rupee amounts.

- An amount at or under the limit passes this check
- An amount over the limit fails and sends the claim to manager review
- If the employee's grade is not in the limits dict (including empty string ""), send to manager review

**Test:** Unit tests verify amounts exactly at the limit pass, amounts one rupee over go to manager review, and different grades get different limits.

### FR2: Deadline Rule (FIN-003)
Check that the expense date is not too old. An expense is at most `rules["max_age_days"]` old if the number of days from the expense date to today is less than or equal to that limit.

- 30 days old or less passes (when max_age_days is 30)
- 31 days old or more fails and refuses the claim with decided_by "FIN-003"
- Dates must be compared as `datetime.date` objects, never as text

**Test:** Unit tests verify that an expense exactly 30 days old passes and 31 days old is refused.

### FR3: Duplicate Rule (FIN-008)
Refuse a claim if an earlier claim from the same employee has the same vendor and expense date. Vendor matching is case-insensitive and ignores extra spaces: "Cafe  Aroma " (double space, trailing space) matches "CAFE AROMA".

- Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` once at the start
- Normalize by collapsing multiple spaces to single spaces, stripping leading/trailing spaces, and converting to uppercase
- Each duplicate check is then a single set lookup
- A duplicate refuses the claim with decided_by "FIN-008"

**Test:** Unit tests verify that a duplicate vendor and date is refused, the same vendor on a different date is not a duplicate, and normalization handles spaces and capitals correctly.

### FR4: Decision Priority
When all three checks pass, the claim is approved with decided_by "AUTO-001". When one or more checks fail, the decision follows this priority:

1. FIN-008 (duplicate) → refused
2. FIN-003 (late) → refused  
3. FIN-001 (over limit or no limit for grade) → manager_review

Refusals always win over manager review. Among refusals, FIN-008 wins over FIN-003.

**Test:** Unit test `test_a_duplicate_wins_over_the_deadline()` verifies this priority.

### FR5: Checks Transparency
Every call to `decide_claim()` returns a list of three check dicts, one per rule, regardless of the outcome. Each check records what was compared and whether it passed:

```python
{
    "rule_id": "FIN-001",
    "name": "Meal limit for grade",
    "checked": "₹2,600 against limit ₹2,500 for grade 3",
    "passed": False
}
```

The "checked" field is a human-readable string showing the actual values compared. This creates an audit trail for every decision.

**Test:** Unit test `test_each_check_says_what_was_compared()` verifies that every check has a truthy "checked" string and a boolean "passed" field.

## Guardrails (What Must Never Happen)

### G1: No External Dependencies
`decide_claim()` must not call an AI model, read files, query a database, or access the system clock. Everything it needs arrives as function arguments. This isolation makes the function:
- Testable without setup (no database, no .env, no API keys)
- Predictable (same inputs always give the same output)
- Fast (no network or I/O waits)
- Safe from prompt injection (a printed instruction on a receipt cannot change the code's logic)

**Enforcement:** Code review confirms no imports of `google.generativeai`, file I/O, database clients, or `datetime.now()`. All tests pass with only the function arguments.

### G2: Conservative Approval
Anything ambiguous or unclear goes to "manager_review", never to "approved". Examples:
- Amount over the meal limit
- Grade not found in the limits dict
- Empty or missing grade

Only claims that clearly pass all three rules get automatic approval. This protects against false positives: it's safer to send a good claim to a manager than to automatically approve a bad one.

**Enforcement:** Unit tests verify that edge cases (grade "", amount exactly one rupee over) go to manager review, not approval.

### G3: Accurate Decision Metadata
The return dict must have the correct `decided_by` value:
- "AUTO-001" only when decision is "approved"
- "FIN-008" only when decision is "refused" due to duplicate
- "FIN-003" only when decision is "refused" due to late expense
- Empty string "" when decision is "manager_review"

An incorrect `decided_by` could mislead the desk or the employee about why a claim was refused.

**Enforcement:** Every unit test checks both `decision` and `decided_by` together. The test suite will catch any mismatch.

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module4.py`): 13 locked tests covering all three rules, edge cases, priority, and the checks list format.
2. **Integration test** (`uv run ask.py`): File a real receipt (RC-14) and verify the desk approves it automatically with AUTO-001.
3. **Code quality** (`uv run check.py`): Verify the code passes style, type, and linting checks.
4. **Earlier modules** (`uv run pytest`): Confirm that changes to `claim_rules.py` don't break earlier functionality.

Success means every test passes and the code is ready for the student to review in the chat page.
