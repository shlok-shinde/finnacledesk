# Module 3a requirement-verification questions

Five questions before I write `requirements.md`. Each has options A-D plus "Other", my
recommended option marked, and a one-line reason. Please fill the `[Answer]:` line under each.

## Q1. How do we enforce that the tool takes no inputs?

| Option | Meaning |
|---|---|
| A (recommended) | A Pydantic `BaseModel` with no fields, used as the input type, so the model sees an empty input schema and can't pass any arguments. |
| B | Check `arguments` is empty inside the tool function and raise an error if not. |
| C | Don't declare any parameters in the function signature (after `ctx: Context`). |
| D | Other (please describe) |

Reason for A: `search_handbook` uses a Pydantic model (`SearchHandbookInput`) to validate inputs, so the same pattern here (an empty model) makes the tool consistent, and the locked test checks `tool.inputSchema` has no properties.

[Answer]: A

## Q2. What error message should appear when a call has no asker in _meta?

| Option | Meaning |
|---|---|
| A (recommended) | `"This tool requires an asker ID in the request metadata"` or similar, so the desk or test knows what's missing. |
| B | `"Unauthorized"` (generic security message). |
| C | `"Missing employee_id"` (suggesting the model should pass it). |
| D | Other (please describe) |

Reason for A: the locked test asserts `"asker" in message.lower()`, so the error must mention "asker"; a clear message helps debugging, and it doesn't suggest the model should pass the ID (which would break the security rule).

[Answer]: A

## Q3. How should claims be sorted (newest first)?

| Option | Meaning |
|---|---|
| A (recommended) | Sort by `submitted_on` descending (most recent submission first), because that's when the employee created the claim. |
| B | Sort by `expense_date` descending (most recent expense first). |
| C | Sort by `claim_id` descending (assuming higher IDs are newer). |
| D | Other (please describe) |

Reason for A: "newest first" in the brief likely means the newest claim (by submission), and the locked test checks claim order: E012's claims are `["EXP-0031", "EXP-0027"]`, which matches `submitted_on` descending (2026-12-02, 2026-11-21).

[Answer]: A

## Q4. The tool's description says dates are YYYY-MM-DD. Should we convert the CSV's dates, or are they already in that format?

| Option | Meaning |
|---|---|
| A (recommended) | They're already YYYY-MM-DD in the CSV, so return them as-is. |
| B | Parse and reformat them to ensure YYYY-MM-DD. |
| C | Convert to ISO 8601 with time (YYYY-MM-DDTHH:MM:SSZ). |
| D | Other (please describe) |

Reason for A: `expense_claims.csv` shows dates like `2026-12-07`, which is already YYYY-MM-DD, so no conversion is needed; the locked test asserts `claim["expense_date"] == "2026-12-07"` (a string comparison).

[Answer]: A

## Q5. Should I add my own test file alongside the locked tests?

| Option | Meaning |
|---|---|
| A (recommended) | Yes: `tests/test_module3a_extra.py`, covering edge cases such as an employee with no claims, logging to stderr not stdout, and the Pydantic model rejecting extra fields. |
| B | No extra tests; the locked file is enough. |
| C | Yes, but only one or two edge-case tests. |
| D | Other (please describe) |

Reason for A: the locked tests cover the happy path (E017 sees EXP-0033, E012 sees two claims, fields present, no inputs, no asker fails), but edge cases (E999 has no claims, logging doesn't break MCP, model validation) would ensure robustness, and the checklist allows an extra test file.

[Answer]: A
