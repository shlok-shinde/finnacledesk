# Module 2 test report

All tests passed and all success criteria met. Real output quoted below.

## Summary

| Test suite / success criterion | Result |
|---|---|
| `uv run pytest tests/test_module2.py` | 6 passed, 1 skipped (live test) |
| `uv run pytest tests/test_module2_extra.py` | 4 passed |
| `uv run pytest` (all tests) | 10 passed, 1 skipped (Module 2 only) |
| `uv run build_index.py` | Ends with "Rules indexed: 12" |
| `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001 (only rule named) |
| `uv run ask.py "What does rule FIN-099 say?" --as E012` | No citation for FIN-099 |
| `uv run check.py` | 8/8 checks PASS |

## 1. Locked tests: `uv run pytest tests/test_module2.py`

```
========================================================= test session starts =========================================================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /run/media/shlok/old SSD/Wokspaces/FinnacleDesk
configfile: pyproject.toml
plugins: langsmith-0.15.1, anyio-4.16.0
collecting ... collecting 7 items                                                                                                                    collected 7 items                                                                                                                     
tests/test_module2.py ......s                                                                                                   [100%]
==================================================== 6 passed, 1 skipped in 0.73s =====================================================
```

**Result:** 6 passed, 1 skipped (the live test, which runs only with `RUN_LIVE=1`).

## 2. Extra tests: `uv run pytest tests/test_module2_extra.py`

```
========================================================= test session starts =========================================================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /run/media/shlok/old SSD/Wokspaces/FinnacleDesk
configfile: pyproject.toml
plugins: langsmith-0.15.1, anyio-4.16.0
collecting ... collecting 4 items                                                                                                                    collected 4 items                                                                                                                     
tests/test_module2_extra.py ....                                                                                                [100%]
========================================================== 4 passed in 0.72s ==========================================================
```

**Result:** All 4 extra tests passed (last rule text, TOP_K passages, deduplication/order, no matches).

## 3. All tests: `uv run pytest`

```
========================================================= test session starts =========================================================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /run/media/shlok/old SSD/Wokspaces/FinnacleDesk
configfile: pyproject.toml
testpaths: tests
plugins: langsmith-0.15.1, anyio-4.16.0
collecting ... collecting 7 items                                                                                                                    collected 11 items                                                                                                                    
tests/test_module2.py ......s                                                                                                   [ 63%]
tests/test_module2_extra.py ....                                                                                                [100%]
==================================================== 10 passed, 1 skipped in 0.72s ====================================================
```

**Result:** 10 passed, 1 skipped. All Module 2 tests pass (Module 1 tests no longer present, as expected).

## 4. Build index: `uv run build_index.py`

Last 7 lines of output:

```
2026-12-18 15:55:49,102 - __main__ - INFO - ============================================================
2026-12-18 15:55:49,102 - __main__ - INFO - ✓ Index building complete!
2026-12-18 15:55:49,102 - __main__ - INFO -   - Handbook: handbook/finance-policy.md
2026-12-18 15:55:49,102 - __main__ - INFO -   - Index: chroma_data/
2026-12-18 15:55:49,102 - __main__ - INFO -   - Rules indexed: 12
2026-12-18 15:55:49,102 - __main__ - INFO - ============================================================
```

**Result:** Ends with "Rules indexed: 12", confirming `split_into_rules()` found all 12 rules.

## 5. Ask about meal limit: `uv run ask.py "What is my meal limit?" --as E012`

Reply excerpt:

```json
{
  "reply": "Based on the FinWorks handbook, your meal limit depends on your grade, which is set out in HR-017 (FIN-001). The limits per meal (the whole bill) for FinWorks staff only, during business travel or a working day spent on client work, are:\n\n* Grade 1: ₹1,500 (FIN-001)\n* Grade 2: ₹2,000 (FIN-001)\n* Grade 3: ₹2,500 (FIN-001)\n\nPlease check your specific grade in HR-017 to know your exact limit (FIN-001).",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Result:** Reply cites FIN-001 (mentioned 4 times in the reply). Citations list contains only FIN-001 (the only rule the reply names). Search score 0.71 (verified confidence level).

## 6. Ask about made-up rule FIN-099: `uv run ask.py "What does rule FIN-099 say?" --as E012`

Reply excerpt:

```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions regarding this or other policies not covered in the handbook, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Result:** No `citations` key in the response. Gemini correctly said FIN-099 doesn't exist, so `found_rule_ids()` returned an empty list, and `handler.py` didn't add a `citations` field. Confidence level is "unsure" with the note "The answer cites no handbook rule."

## 7. Setup check: `uv run check.py`

```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** All 8 checks PASS (Module 2 added the "Handbook index exists" check).

## Notes

- **How RAG works:** The handbook is split into 12 passages (one per rule), each embedded with Gemini's `gemini-embedding-2` model (task type `RETRIEVAL_DOCUMENT`). When a question comes in, it's embedded with the same model (task type `RETRIEVAL_QUERY`), and Chroma finds the 5 closest passages by cosine similarity. These passages are given to Gemini as context, and `found_rule_ids()` ensures only rules the search actually found (not made-up ones like FIN-099) appear as sources.

- **Score explanation:** The score is `1.0 - cosine_distance`, clamped to [0, 1]. A score of 0.71 means the question and the passage's embedding had a cosine distance of 0.29, indicating good semantic match.

- **Deduplication:** When Gemini mentions a rule multiple times (like "FIN-001" appears 4 times in the meal limit reply), `found_rule_ids()` returns it only once, at the position where it's first mentioned, so the citations list doesn't have duplicates.

- **LangSmith warnings:** `403 Forbidden` warnings appear as in Module 1; they don't affect functionality.
