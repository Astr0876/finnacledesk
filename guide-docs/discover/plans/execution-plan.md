# Execution Plan — Module 1

## File changed

| File | Action |
|---|---|
| `gemini_client.py` | Fill the body of `call_gemini()` |

No other file is added or changed.

---

## What the body will do, in order

1. **Record the start time** using `time.time()` before the first attempt, so
   the duration includes every retry and every wait between retries.

2. **Define an inner helper** `_attempt()` decorated with tenacity's `@retry`:
   - `stop=stop_after_attempt(3)` — give up after 3 total calls
   - `wait=wait_exponential(multiplier=1, min=1, max=4)` — wait 1 s, then up
     to 4 s, between attempts
   - `reraise=True` — after the third failure, tenacity re-raises the last
     exception so we can catch it in the outer function

   Inside `_attempt()`:
   - Create `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
   - Call `client.models.generate_content(model=MODEL_NAME, contents=message_text,
     config=types.GenerateContentConfig(system_instruction=system_instruction))`.
   - Return the response object.

   Placing the retry here (inside the body, not as a second decorator on
   `call_gemini`) keeps `@traceable` as the only decorator on `call_gemini`,
   as required.

3. **Call `_attempt()`** inside a `try/except`. If it raises (all 3 attempts
   exhausted), compute the elapsed time and raise `GeminiAPIError` with a short
   message.

4. **On success**, read `response.usage_metadata` for the three token counts,
   compute elapsed time, and return the dict:
   ```python
   {
       "reply": response.text or "",
       "usage_metadata": {
           "input_tokens":  response.usage_metadata.prompt_token_count,
           "output_tokens": response.usage_metadata.candidates_token_count,
           "total_tokens":  response.usage_metadata.total_token_count,
       },
       "duration": time.time() - start,
   }
   ```

---

## Tests that must pass

All six tests in `tests/test_module1.py` (the live test is skipped unless
`RUN_LIVE=1`):

| Test | What it checks |
|---|---|
| `test_it_returns_the_answer` | `reply == "Hello from Gemini."` |
| `test_it_returns_the_real_token_counts` | exact counts from `usage_metadata` |
| `test_it_sends_the_question_and_the_instruction` | model, contents, config passed correctly |
| `test_it_reports_how_long_the_call_took` | `duration >= 0` and is a number |
| `test_a_failure_is_retried` | one failure then success, 2 total calls |
| `test_it_gives_up_after_three_attempts` | raises `GeminiAPIError`, 3 total calls |

---

## What this plan does not do

- No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, `pyproject.toml`,
  or any file in `ui/` or `tests/`.
- No conversation history (Module 3).
- No image support (out of scope for Module 1).
