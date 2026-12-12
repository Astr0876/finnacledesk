# Requirement Verification Questions — Module 1

Before I write the requirements document I want to confirm two points.
Everything else is fully specified by the module prompt; my assumptions for those
are listed after the questions.

---

## Q1 — What counts as a retryable error?

The prompt says retry when Gemini is "busy". In practice, any exception
(`RuntimeError`, a network error, a Google API exception) can mean the service
is temporarily unavailable. The locked tests inject a plain `RuntimeError` and
expect a retry.

**A** Retry on *any* exception (safest match for the locked tests). ← **recommended**
**B** Retry only on specific HTTP 429 / 503 status exceptions.
**C** Retry only on the Google SDK's own exception types.
**D** Other (please describe).

[Answer]: **A** Retry on *any* exception (safest match for the locked tests).

---

## Q2 — Where should the retry wait happen relative to the duration timer?

`duration` must include "any retries". That means the timer starts before the
first attempt and stops after the last one (whether it succeeds or raises
`GeminiAPIError`).

**A** Start the timer before the first attempt; stop it after the final
   result or after raising `GeminiAPIError`. ← **recommended**
**B** Measure only the successful call, not the waits between retries.
**C** Other (please describe).

[Answer]: **A** Start the timer before the first attempt; stop it after the final
   result or after raising `GeminiAPIError`.

---

## Assumptions I am making (no answer needed)

1. **`reply` when the response has no text** — I will return `""` (empty string),
   as the docstring says `"" if there is none`.

2. **tenacity decorator vs. inner function** — The `@traceable` decorator on
   `call_gemini` must stay as the outermost decorator. I will put the tenacity
   retry logic inside the function body (a nested helper), not as an additional
   decorator on `call_gemini` itself, so the `@traceable` line is undisturbed.

3. **`google-genai` version** — The installed version is 3.6.1. The
   `client.models.generate_content(...)` call signature the prompt specifies is
   correct for this version. I will use it as written.

4. **`pyproject.toml`** — I will not touch it.

5. **No extra files** — The only file I will change is `gemini_client.py`.
