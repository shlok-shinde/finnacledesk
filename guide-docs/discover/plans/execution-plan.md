# Module 1 execution plan

## Files to change

1. **`gemini_client.py`** (modify): fill the body of `call_gemini(message_text, system_instruction)` with the retry decorator and the Gemini call logic (about 30 lines inside the function, replacing the `raise NotImplementedError`).

2. **`tests/test_module1_extra.py`** (create): four extra tests that the locked file does not cover:
   - `test_duration_includes_retry_waits`: assert duration > wait time when one retry happens.
   - `test_missing_usage_metadata_is_retried`: monkeypatch the response to have `usage_metadata=None`, assert retry and final `GeminiAPIError`.
   - `test_error_message_is_short_and_has_no_key`: trigger 3 failures, catch the `GeminiAPIError`, assert message length < 100 chars and that a fake key string does not appear in it.
   - `test_no_key_in_logs`: use `caplog` to capture logs, set a fake key in the environment, trigger a call, assert the key string does not appear in any log record.

## Tests to run

1. **`uv run pytest tests/test_module1.py`**: locked tests (8 tests total, 7 run, 1 live test skipped). All 7 must pass.
2. **`uv run pytest tests/test_module1_extra.py`**: the 4 extra tests. All must pass.
3. **`uv run pytest`** (all tests): confirms no test file is broken.
4. **`uv run ask.py "What is FinnacleDesk?" --as E012`**: live call through the CLI, expecting JSON output with `reply` (non-empty string) and `usage` showing `input_tokens`, `output_tokens`, `total_tokens` all > 0.
5. **`uv run check.py`**: all 7 checks must print `PASS`.
6. **POST /api/chat route test with TestClient**: send `{"message": "Hello", "employee_id": "E012", "history": [], "image": null, "image_mime": null}`, assert 200 response with `reply`, `steps`, `usage` keys.

## What we will not do (out of scope for Module 1)

- Conversation history (Module 3).
- Image input (mentioned in `handler.py`, but Module 1 is text only).
- Caching or cost optimization beyond the standard retry.
- Streaming responses.
- Multiple models or fallback logic.
- Custom system instructions per employee (the desk uses one instruction for everyone).

## Work estimate

- Code: 30 lines in `call_gemini()`, 60 lines in `tests/test_module1_extra.py`. About 15 minutes.
- Test run and fix: 10 minutes (the fake client in the locked tests is already battle-tested, so the main risk is the extra tests' setup).
- `check.py` and route test: 5 minutes.
- Total: about 30 minutes of focused work.
