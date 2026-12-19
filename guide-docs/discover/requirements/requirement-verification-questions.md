# Requirement Verification Questions: Module 4

## Questions

### 1. Rule execution order when multiple rules fail
When more than one rule fails (for example, both over the meal limit and past the deadline), which decision should win?

A. The first failed rule in order (FIN-001 over FIN-003)  
B. Refusals (FIN-003, FIN-008) win over manager_review (FIN-001)  
C. FIN-008 (duplicate) always wins if it fails  
D. Other (please describe)

**Recommended:** B - Based on test `test_a_duplicate_wins_over_the_deadline()`, FIN-008 takes priority. Refusals should win over manager_review because a refusal is definitive.

[Answer]: B

### 2. Vendor normalization details
When comparing vendor names for duplicates, should we:

A. Remove all spaces and convert to uppercase  
B. Collapse multiple spaces to single spaces, strip leading/trailing spaces, and convert to uppercase  
C. Only strip leading/trailing spaces and convert to uppercase  
D. Other (please describe)

**Recommended:** B - "Cafe  Aroma " (with double space and trailing space) should match "CAFE AROMA". This requires collapsing internal spaces.

[Answer]: B

### 3. Date comparison for the deadline rule
For FIN-003, if today is 2026-12-09 and the expense is 2026-11-09:

A. That's exactly 30 days old and passes (30 or fewer days)  
B. That's 31 days old and fails (strict 30-day limit)  
C. Other (please describe)

**Recommended:** A - The test `test_thirty_days_old_passes()` checks expense_date="2026-11-09" against TODAY=date(2026, 12, 9). That's 30 days exactly and should pass. The rule is "at most max_age_days old".

[Answer]: A

### 4. Grade with no meal limit
If an employee's grade is "4" and the rules dict only has limits for grades "1", "2", "3":

A. Treat it as 0 limit (everything fails)  
B. Send to manager_review  
C. Treat it as the highest known limit  
D. Other (please describe)

**Recommended:** B - The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` and the requirement "anything not clearly fine goes to manager_review" make this clear.

[Answer]: B

### 5. Empty or missing grade
If grade is an empty string "" or None:

A. Send to manager_review  
B. Refuse the claim  
C. Use a default grade  
D. Other (please describe)

**Recommended:** A - Same as question 4. Test confirms this with `test_no_known_limit_for_the_grade_goes_to_the_manager()` using grade="".

[Answer]: A

### 6. Checks list structure
The "checked" field in each check should contain:

A. A human-readable string describing what was compared (e.g., "₹2,600 against limit ₹2,500")  
B. A dict with structured data  
C. Just the values being compared  
D. Other (please describe)

**Recommended:** A - The test `test_each_check_says_what_was_compared()` requires `check["checked"]` to be truthy and human-readable. Looking at `claim_decision.py`, it formats amounts as strings like "₹2,600 against the limit of ₹2,500".

[Answer]: A

## Assumptions

1. **Date parsing**: The `expense_date` field in the claim dict is a string in "YYYY-MM-DD" format and needs to be parsed to `datetime.date` for comparison.

2. **Earlier claims format**: Each entry in `earlier_claims` has at least `vendor` (string) and `expense_date` (string in "YYYY-MM-DD" format).

3. **Amount type**: The `amount` field in the claim dict could be either a float or int, so we should handle both.

4. **Rules dict structure**: The `rules` dict always has the structure shown in the tests: `{"meal_limit": {grade: amount, ...}, "max_age_days": int}`.

5. **Decision priority**: When multiple checks fail, refusals (FIN-003, FIN-008) take priority over manager_review. Among refusals, FIN-008 (duplicate) takes priority over FIN-003 (deadline), as shown in `test_a_duplicate_wins_over_the_deadline()`.

6. **All checks always run**: Even if a claim will be refused or sent to manager review, all three checks are executed and recorded in the checks list. This is important for transparency and audit trails.
