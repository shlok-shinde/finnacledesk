# Code Generation Plan: Module 4

## Steps

### Step 1: Parse the expense date
- [x] Convert `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` object using `datetime.date.fromisoformat()`
- [x] This allows date arithmetic for the FIN-003 deadline check

### Step 2: Build the duplicate lookup set
- [x] Create an empty set to hold `(normalized_vendor, date)` tuples
- [x] For each entry in `earlier_claims`:
  - Parse the expense_date string to `datetime.date`
  - Normalize the vendor: strip whitespace, collapse multiple spaces to single space, convert to uppercase using `" ".join(vendor.split()).upper()`
  - Add the `(normalized_vendor, date)` tuple to the set
- [x] This gives O(1) lookup for duplicate checking

### Step 3: Check FIN-001 (Meal limit)
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] If the grade is not in the dict (returns None), mark the check as failed
- [x] If the grade exists, compare `claim["amount"]` <= limit
- [x] Create the check dict with:
  - `rule_id`: "FIN-001"
  - `name`: "Meal limit for grade"
  - `checked`: Human-readable string showing amount, limit, and grade
  - `passed`: True if grade exists and amount <= limit, False otherwise

### Step 4: Check FIN-003 (Deadline)
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Get max age from `rules["max_age_days"]`
- [x] Check if `age <= max_age_days` (30 days passes, 31 fails)
- [x] Create the check dict with:
  - `rule_id`: "FIN-003"
  - `name`: "Expense within deadline"
  - `checked`: Human-readable string showing the expense date, age in days, and deadline
  - `passed`: True if age <= max_age_days, False otherwise

### Step 5: Check FIN-008 (Duplicate)
- [x] Normalize the claim's vendor the same way: `" ".join(claim["vendor"].split()).upper()`
- [x] Check if `(normalized_vendor, expense_date)` is in the duplicate lookup set
- [x] Create the check dict with:
  - `rule_id`: "FIN-008"
  - `name`: "Not a duplicate"
  - `checked`: Human-readable string showing vendor and date
  - `passed`: True if NOT in the set (not a duplicate), False if it is in the set (is a duplicate)

### Step 6: Determine the decision and decided_by
- [x] Collect all three checks into a list `[fin001_check, fin003_check, fin008_check]`
- [x] Apply priority logic:
  - If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if FIN-003 failed (late): `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if FIN-001 failed (over limit or no limit): `decision = "manager_review"`, `decided_by = ""`
  - Else all passed: `decision = "approved"`, `decided_by = "AUTO-001"`

### Step 7: Return the structured result
- [x] Return a dict with:
  - `"decision"`: one of "approved", "refused", "manager_review"
  - `"decided_by"`: "AUTO-001", "FIN-003", "FIN-008", or ""
  - `"checks"`: the list of three check dicts

### Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and verify all 13 tests pass
- [x] Run `uv run pytest` and verify all earlier module tests still pass
- [x] Run `uv run check.py` and verify no style, type, or linting errors

### Step 9: Integration test
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [x] Then run `uv run ask.py "Yes, file it" --as E012`
- [x] Verify output shows "Approved automatically (AUTO-001)"

## Implementation Notes

- **Vendor normalization**: Use `" ".join(vendor.split())` which splits on any whitespace, removes empty strings, and joins with single spaces. Then `.upper()` for case-insensitivity.
- **Date parsing**: `datetime.date.fromisoformat("2026-12-07")` handles the YYYY-MM-DD format directly.
- **Date arithmetic**: Subtracting two date objects gives a `timedelta`, access `.days` to get the integer day count.
- **Conservative defaults**: Any unclear situation (grade not found, empty grade) goes to manager_review by marking the FIN-001 check as failed.
- **Human-readable checks**: Format amounts with rupee symbol and commas for readability in the audit trail.
