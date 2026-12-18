# Module 1 code generation plan

Each step has a checkbox. I'll tick it in the same turn as I complete the step.

## Step 1: Fill `call_gemini()` in `gemini_client.py`

- [x] 1.1. Add the `@retry` decorator from tenacity above the function (below the existing `@traceable` line): `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.
- [x] 1.2. Inside the function body, start the duration timer: `start_time = time.perf_counter()`.
- [x] 1.3. Wrap the Gemini call in a try-except that converts tenacity's `RetryError` into `GeminiAPIError`:
  - [x] 1.3.1. Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
  - [x] 1.3.2. Build the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`.
  - [x] 1.3.3. Call Gemini: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`.
  - [x] 1.3.4. Check that `response.usage_metadata` exists and has all three counts; if not, raise `ValueError("Missing usage_metadata")` so tenacity retries.
  - [x] 1.3.5. Extract the reply: `reply = response.text if hasattr(response, 'text') and response.text else ""`.
  - [x] 1.3.6. Extract token counts: `usage = response.usage_metadata`; build the dict with `input_tokens`, `output_tokens`, `total_tokens`.
  - [x] 1.3.7. Stop the timer: `duration = time.perf_counter() - start_time`.
  - [x] 1.3.8. Log success at INFO level: `logger.info(f"Gemini call succeeded: {usage.total_token_count} tokens in {duration:.2f}s")`.
  - [x] 1.3.9. Return the dict: `{"reply": reply, "usage_metadata": {...}, "duration": duration}`.
- [x] 1.4. Catch `RetryError` from tenacity, extract the last exception's class name, log it, and raise `GeminiAPIError(f"Gemini call failed after 3 attempts: {last_exception_class}")`.
- [x] 1.5. Add logging for each retry attempt failure at INFO level (tenacity's `before_sleep` callback or a manual log inside the try).

## Step 2: Create `tests/test_module1_extra.py`

- [x] 2.1. Add imports: `pytest`, `time`, `logging`, `gemini_client`, `call_gemini`, `GeminiAPIError`, `genai`, `types`, `SimpleNamespace`.
- [x] 2.2. Write `test_duration_includes_retry_waits`:
  - [x] 2.2.1. Monkeypatch `genai.Client` to fail once then succeed.
  - [x] 2.2.2. Record start time, call `call_gemini()`, record end time.
  - [x] 2.2.3. Assert returned `duration` is at least 1 second (the first exponential wait).
- [x] 2.3. Write `test_missing_usage_metadata_is_retried`:
  - [x] 2.3.1. Monkeypatch `genai.Client` to return a response with `usage_metadata=None` three times.
  - [x] 2.3.2. Assert `GeminiAPIError` is raised.
  - [x] 2.3.3. Assert the fake client was called 3 times.
- [x] 2.4. Write `test_error_message_is_short_and_has_no_key`:
  - [x] 2.4.1. Set a fake key in the environment: `monkeypatch.setenv("GEMINI_API_KEY", "fake-AIzaTest123")`.
  - [x] 2.4.2. Monkeypatch `genai.Client` to raise `RuntimeError` three times.
  - [x] 2.4.3. Catch the `GeminiAPIError`, assert message length < 100 and `"fake-AIzaTest123"` not in message.
- [x] 2.5. Write `test_no_key_in_logs`:
  - [x] 2.5.1. Use pytest's `caplog` fixture to capture logs at INFO level.
  - [x] 2.5.2. Set a fake key in the environment: `monkeypatch.setenv("GEMINI_API_KEY", "fake-AIzaTest456")`.
  - [x] 2.5.3. Monkeypatch `genai.Client` to succeed immediately.
  - [x] 2.5.4. Call `call_gemini()`.
  - [x] 2.5.5. Assert `"fake-AIzaTest456"` does not appear in any `caplog.text`.

## Step 3: Run all tests and verify success criteria

- [x] 3.1. Run `uv run pytest tests/test_module1.py` and confirm 7 passed, 1 skipped (the live test).
- [x] 3.2. Run `uv run pytest tests/test_module1_extra.py` and confirm all 4 passed.
- [x] 3.3. Run `uv run pytest` (all tests) and confirm all passed.
- [x] 3.4. Run `uv run ask.py "What is FinnacleDesk?" --as E012` and confirm JSON output has `reply` (non-empty) and `usage` with `input_tokens`, `output_tokens`, `total_tokens` all > 0.
- [x] 3.5. Run `uv run check.py` and confirm all 7 checks print `PASS`.
- [x] 3.6. Run the POST /api/chat route test with TestClient in a temporary test script, confirm 200 response with `reply`, `steps`, `usage`.

## Step 4: Write test report

- [x] 4.1. Create `guide-docs/build/test-report.md` with the real output from each test run, quoted exactly, and a summary table.
