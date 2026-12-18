# Module 1 requirement-verification questions

Five questions before I write `requirements.md`. Each has options A-D plus "Other", my
recommended option marked, and a one-line reason. Please fill the `[Answer]:` line under each.

## Q1. Which failures should be retried?

| Option | Meaning |
|---|---|
| A (recommended) | Every exception `generate_content(...)` raises: transient overloads (503/429), network timeouts, and also permanent errors such as an invalid key. Simple, and it still ends in `GeminiAPIError` after 3 attempts. |
| B | Only errors that look transient (timeouts, 429, 5xx); permanent errors fail fast. |
| C | Only network-level exceptions; treat API-reported errors as final. |
| D | Other (please describe) |

Reason for A: the locked tests raise a bare `RuntimeError("503 ...")` and still expect a retry,
so retrying every exception is the behaviour the tests pin down, and it costs at most two short
extra attempts before the friendly reply.

[Answer]: A

## Q2. If Gemini answers but `usage_metadata` is missing or has `None` counts, what should happen?

| Option | Meaning |
|---|---|
| A | Return the reply with zeros for the missing counts. |
| B (recommended) | Treat it as a failed attempt: retry, and after 3 failures raise `GeminiAPIError`. |
| C | Raise `GeminiAPIError` immediately, without retrying. |
| D | Other (please describe) |

Reason for B: the whole point of the module is that cost reporting comes from real numbers, so a
reply we cannot price is not a deliverable answer; retrying gives Gemini one more chance to send
them, and the desk still answers politely if it never does.

[Answer]: B

## Q3. Should I add my own test file alongside the locked tests?

| Option | Meaning |
|---|---|
| A (recommended) | Yes: `tests/test_module1_extra.py`, covering that `duration` covers retries, that the error message is short, and that no key material appears in logs. |
| B | No extra tests; the locked file is enough. |
| C | Yes, but only a retry-timing test. |
| D | Other (please describe) |

Reason for A: the locked tests do not check the duration across retries or the error text, and
the checklist allows an extra test file of my own.

[Answer]: A

## Q4. What should appear in the logs while calling Gemini?

| Option | Meaning |
|---|---|
| A (recommended) | `INFO` lines for attempt failures and a success line with token counts and duration; never the key, the prompt, or the reply. |
| B | Quiet logging: only warnings and errors. |
| C | `DEBUG` level for everything, for learning. |
| D | Other (please describe) |

Reason for A: failures and token counts are exactly what a service desk operator needs when a
cost or an outage is questioned, and prompts/replies stay between the employee and Gemini.

[Answer]:  A

## Q5. If the live call fails because `MODEL_NAME` ("gemini-3.5-flash-lite") is not accepted by the API, what should I do?

| Option | Meaning |
|---|---|
| A (recommended) | Stop, show you the real API error, and wait for your decision, because `MODEL_NAME` is a given line I must not change on my own. |
| B | Change `MODEL_NAME` to the closest working model after checking Google's model list, and tell you. |
| C | Keep retrying the same model. |
| D | Other (please describe) |

Reason for A: the module brief says only the body of `call_gemini()` is mine, so a model-name
change is your call, not mine.

[Answer]: A
