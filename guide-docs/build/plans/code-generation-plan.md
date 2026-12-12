# Code Generation Plan — Module 1

One file changes: `gemini_client.py`. All steps are inside `call_gemini()`.

---

## Steps

- [x] **Step 1 — Start the timer**
  Add `start = time.time()` as the first line of `call_gemini()`. `time` is
  already imported. This timestamp is used in every return and raise path so
  `duration` always covers the full elapsed time including retries.

- [x] **Step 2 — Define the inner retry helper `_attempt()`**
  Inside `call_gemini()`, define a nested function decorated with tenacity:

  ```python
  @retry(
      stop=stop_after_attempt(3),
      wait=wait_exponential(multiplier=1, min=1, max=4),
      reraise=True,
  )
  def _attempt():
      client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
      return client.models.generate_content(
          model=MODEL_NAME,
          contents=message_text,
          config=types.GenerateContentConfig(system_instruction=system_instruction),
      )
  ```

  Why a nested function? The `@traceable` decorator on `call_gemini` must be
  the outermost (and only) decorator on that function. If we added `@retry`
  directly to `call_gemini`, it would wrap the wrong layer. Putting `@retry` on
  the inner `_attempt()` keeps the two concerns separate: tenacity handles
  retries, LangSmith handles tracing.

  `reraise=True` tells tenacity to re-raise the original exception after the
  third failure, rather than raising its own `RetryError`. That lets our `except`
  block below catch it cleanly.

- [x] **Step 3 — Call `_attempt()` and handle total failure**
  Wrap the call in a `try/except`:

  ```python
  try:
      response = _attempt()
  except Exception as e:
      raise GeminiAPIError(f"Gemini call failed after 3 attempts: {e}") from e
  ```

  Any exception that escapes all three tenacity attempts arrives here and becomes
  a `GeminiAPIError`, which `handler.py` catches and turns into a friendly reply.
  The `duration` is not returned on this path — that is correct, because
  `handler.py` omits the `usage` field when a `GeminiAPIError` is raised.

- [x] **Step 4 — Read the token counts from the response**
  Read the three fields from `response.usage_metadata` by their real attribute
  names:

  ```python
  usage = response.usage_metadata
  ```

  Then build the `usage_metadata` dict for the return value:

  ```python
  "usage_metadata": {
      "input_tokens":  usage.prompt_token_count,
      "output_tokens": usage.candidates_token_count,
      "total_tokens":  usage.total_token_count,
  }
  ```

  Never default these to zero or any other value. If the attribute is missing
  the error should surface, not be silenced.

- [x] **Step 5 — Return the result dict**
  Compute elapsed time and assemble the return value:

  ```python
  return {
      "reply": response.text or "",
      "usage_metadata": {
          "input_tokens":  usage.prompt_token_count,
          "output_tokens": usage.candidates_token_count,
          "total_tokens":  usage.total_token_count,
      },
      "duration": time.time() - start,
  }
  ```

  `response.text or ""` handles the case where Gemini returns no text.

- [x] **Step 6 — Run the tests**
  Run `uv run pytest tests/test_module1.py` and confirm all non-live tests pass.

- [x] **Step 7 — Run `check.py`**
  Run `uv run check.py` and confirm every line passes.

- [x] **Step 8 — Run the CLI smoke test**
  Run `uv run ask.py "What is FinnacleDesk?" --as E012` and confirm the output
  contains a non-empty `reply` and `usage` with token counts above zero.

- [x] **Step 9 — Key safety check on staged files**
  Run:
  ```
  git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"
  ```
  Confirm nothing is printed.
