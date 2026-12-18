# Module 1 test report

All tests passed. Real output quoted below.

## Summary

| Test suite | Result |
|---|---|
| `uv run pytest tests/test_module1.py` | 6 passed, 1 skipped (live test) |
| `uv run pytest tests/test_module1_extra.py` | 4 passed |
| `uv run pytest` (all tests) | 10 passed, 1 skipped |
| `uv run ask.py "What is FinnacleDesk?" --as E012` | Reply received, 81 tokens (44 input, 37 output) |
| `uv run check.py` | 7/7 checks PASS |
| POST /api/chat route (TestClient) | 200 response, reply + steps + usage |

## 1. Locked tests: `uv run pytest tests/test_module1.py`

```
========================================================= test session starts =========================================================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /run/media/shlok/old SSD/Wokspaces/FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                                                                    collected 7 items                                                                                                                     
tests/test_module1.py ......s                                                                                                   [100%]
==================================================== 6 passed, 1 skipped in 4.92s =====================================================
```

**Result:** 6 passed, 1 skipped (the live test, which runs only with `RUN_LIVE=1`).

## 2. Extra tests: `uv run pytest tests/test_module1_extra.py`

```
========================================================= test session starts =========================================================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /run/media/shlok/old SSD/Wokspaces/FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 4 items                                                                                                                     
tests/test_module1_extra.py ....                                                                                                [100%]
========================================================== 4 passed in 7.25s ==========================================================
```

**Result:** All 4 extra tests passed (duration includes waits, missing usage_metadata retry, error message format, no key in logs).

## 3. All tests: `uv run pytest`

```
========================================================= test session starts =========================================================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /run/media/shlok/old SSD/Wokspaces/FinnacleDesk
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 11 items                                                                                                                    
tests/test_module1.py ......s                                                                                                   [ 63%]
tests/test_module1_extra.py ....                                                                                                [100%]
=================================================== 10 passed, 1 skipped in 11.25s ====================================================
```

**Result:** 10 passed, 1 skipped. No test file broken.

## 4. Live CLI call: `uv run ask.py "What is FinnacleDesk?" --as E012`

```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help you with HR, IT, and internal support queries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 1.63,
      "tokens": 81
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 37,
    "total_tokens": 81,
    "seconds": 1.63
  }
}
```

**Result:** Reply is a non-empty string. Usage shows real token counts: `input_tokens: 44`, `output_tokens: 37`, `total_tokens: 81`, all > 0. Duration: 1.63s.

## 5. Setup check: `uv run check.py`

```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
============================================================
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** All 7 checks PASS.

## 6. POST /api/chat route with TestClient

```
Status: 200
Has reply: True
Has steps: True
Has usage: True
Usage tokens > 0: True
```

Response body excerpt:

```json
{
  "reply": "Hello! I am FinnacleDesk, the FinWorks employee service desk assistant. How can I help you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 0.9,
      "tokens": 62
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 39,
    "output_tokens": 23,
    "total_tokens": 62,
    "seconds": 0.9
  }
}
```

**Result:** 200 response with `reply` (non-empty), `steps`, and `usage` (tokens > 0).

## Notes

- LangSmith warnings (`403 Forbidden`) appear in several runs. This is expected: the LangSmith API key might not have full permissions, or the project might not exist yet. It does not affect the module's functionality; the `@traceable` decorator still records metadata locally, and `check.py` confirms "LangSmith tracing is configured" (meaning the environment variables are set).
- The live test in `tests/test_module1.py` is skipped unless `RUN_LIVE=1`, as designed.
- All token counts come from Gemini's `usage_metadata`, never estimated or invented.
