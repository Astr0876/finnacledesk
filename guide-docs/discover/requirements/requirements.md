# Requirements — Module 1

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in
`gemini_client.py` so FinnacleDesk can send a question to Gemini and get back
a reply with real token counts, retrying automatically if Gemini is temporarily
unavailable.

---

## Functional requirements

### FR1 — Make the Gemini call

`call_gemini` must create a `genai.Client` using the API key from the
environment (`os.getenv("GEMINI_API_KEY")`) and call
`client.models.generate_content` with:
- `model=MODEL_NAME`
- `contents=message_text`
- `config=types.GenerateContentConfig(system_instruction=system_instruction)`

**Test:** `test_it_sends_the_question_and_the_instruction` checks that the
recorded call carries exactly these values.

### FR2 — Return the reply text

The function must return a dict containing `reply`: the text from the response.
If the response has no text, `reply` must be `""`.

**Test:** `test_it_returns_the_answer` asserts `reply == "Hello from Gemini."`.

### FR3 — Return real token counts

The dict must contain `usage_metadata` with three keys read directly from
`response.usage_metadata`:
- `input_tokens` ← `prompt_token_count`
- `output_tokens` ← `candidates_token_count`
- `total_tokens` ← `total_token_count`

These must never be estimated or invented; LangSmith derives its cost report
from them.

**Test:** `test_it_returns_the_real_token_counts` asserts
`{"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}`.

### FR4 — Return call duration

The dict must contain `duration`: a non-negative number (int or float) of
seconds the call took, measured from before the first attempt to after the
final outcome, including any retry waits.

**Test:** `test_it_reports_how_long_the_call_took` asserts
`isinstance(duration, (int, float)) and duration >= 0`.

### FR5 — Retry on any exception, up to 3 attempts total

If the Gemini call raises any exception, the function must try again, up to
3 attempts in total, using tenacity with
`stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.
The retry logic must live inside the function body (not as an extra decorator
on `call_gemini`), so the `@traceable` decorator remains the outermost one.

**Test:** `test_a_failure_is_retried` injects one `RuntimeError` then `"ok"`;
asserts the reply arrives and that exactly 2 calls were made.

### FR6 — Raise `GeminiAPIError` after 3 failed attempts

If all 3 attempts fail, the function must raise `GeminiAPIError` with a short
message. `handler.py` catches this and returns a user-friendly reply.

**Test:** `test_it_gives_up_after_three_attempts` injects five `RuntimeError`s;
asserts `GeminiAPIError` is raised and exactly 3 calls were made.

---

## Guardrails (what must never happen)

| Rule | How the code enforces it |
|---|---|
| The API key must never appear in logs, output, or any file | The key is read with `os.getenv(...)` at call time and never stored, printed, or logged |
| Token counts must never be invented | Counts are read from `response.usage_metadata` only; no defaults or estimates |
| `@traceable` must remain the outermost decorator | Retry logic is a nested helper inside the function body, not an extra decorator |
| `pyproject.toml` versions are not changed | File is not touched |

---

## Scope

One file changes: `gemini_client.py`. Nothing else is added or modified.
