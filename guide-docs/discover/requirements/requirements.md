# Module 1 requirements: the Gemini call

## Goal

Fill `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can ask Gemini one question and show employees the answer, its real token counts, and how long it took. When Gemini is overloaded or the network is slow, the call retries automatically, so employees still get a reply; when all retries fail, the desk shows a friendly message instead of a stack trace.

## Functional requirements

Each requirement has one test that proves it, either in the locked `tests/test_module1.py` or the extra test file `tests/test_module1_extra.py`.

**R1. One question in, one answer out with real token counts.** `call_gemini(message_text, system_instruction)` creates a Gemini client with the key from `.env`, calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`, reads the answer text from `response.text` (or `""` if Gemini returns none), reads `input_tokens`, `output_tokens`, `total_tokens` from `response.usage_metadata` (`prompt_token_count`, `candidates_token_count`, `total_token_count`), and returns a dict with keys `reply`, `usage_metadata`, `duration`. **Never estimate or invent token counts;** LangSmith's cost dashboard comes from these numbers, and an invented count charges the wrong team. *Locked test:* `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`, `test_it_sends_the_question_and_the_instruction`.

**R2. Retry on failure, at most 3 attempts in all.** Any exception from `generate_content(...)` triggers a retry: 503 overload, network timeout, or even a permanent error such as an invalid key (which still fails politely after 3 tries). Use tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator. The wait is roughly 1s after the first failure, 2s after the second. After the third failed attempt, tenacity raises `RetryError`; convert it into `GeminiAPIError` with a short message (one line, naming the underlying error class such as `RuntimeError`, but never including the key or the prompt). *Locked test:* `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`. *Extra test:* `test_error_message_is_short_and_has_no_key`.

**R3. Duration covers the whole call, including retries and waits.** Measure with `time.perf_counter()` before the first attempt, again after the final success or failure, and return `duration` as a float in seconds. *Locked test:* `test_it_reports_how_long_the_call_took`. *Extra test:* `test_duration_includes_retry_waits`.

**R4. Missing token counts are treated as a failure.** If `response.usage_metadata` is `None` or any of `prompt_token_count`, `candidates_token_count`, `total_token_count` is `None`, raise an exception so tenacity retries. After 3 such attempts, `GeminiAPIError` is raised, and the desk tells the employee "I'm having trouble connecting." *Extra test:* `test_missing_usage_metadata_is_retried`.

**R5. The key stays in `.env` and is never printed or logged.** The client reads `GEMINI_API_KEY` through `os.getenv(...)`. No log statement, error message, or file contains the key, the prompt text, or the reply text. Logs may show attempt numbers, token counts, duration, and error class names, all at `INFO` level. *Extra test:* `test_no_key_in_logs` (captures logs with `caplog`, sends a fake key through the environment, and asserts the key string does not appear). *Finish check:* `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing.

**R6. The `@traceable` decorator stays as given.** It sends each call to LangSmith as an LLM step with model name, tokens, and cost. The decorator reads `usage_metadata` from the returned dict, so the dict's keys must match what LangSmith expects: `input_tokens`, `output_tokens`, `total_tokens` (not `prompt_token_count`). *Locked test:* implicitly covered by `test_it_returns_the_real_token_counts` checking the dict keys.

## Guardrails (what must never happen)

**G1. Never invent token counts.** If `usage_metadata` is missing or incomplete, the call fails and retries; it does not return zeros or estimates. This is enforced by raising an exception inside the retry loop when counts are `None`.

**G2. Never leak the API key.** The key is read from the environment once per call and is not stored in variables that log statements see, is not part of exception messages, and is not written to any file. Code review and the extra test enforce this.

**G3. Never change given files or locked tests.** Only `gemini_client.py` (the body of `call_gemini()`) and the new extra test file are written. `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, the imports in `gemini_client.py`, and the `@traceable` line all stay exactly as given. Git history will show only those two files changed.

## Success criteria (how we know it works)

1. `uv run pytest tests/test_module1.py` passes all tests except the one marked `live` (which is skipped unless `RUN_LIVE=1`).
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a `reply` and a `usage` object showing `input_tokens`, `output_tokens`, `total_tokens` all above zero.
3. `uv run check.py` passes every check (all lines say `PASS`).
4. The key check on staged files prints nothing (or empty output): `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`.

Estimated size: about 30 lines of Python in `call_gemini()`, plus 50 lines of extra tests.
