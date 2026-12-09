# Code Generation Plan - Module 1

## File: `gemini_client.py`

### Step 1: Add retry decorator
- [x] Add `@retry` decorator from tenacity above the `@traceable` line
- [x] Configure with `stop_after_attempt(3)` - maximum 3 total attempts
- [x] Configure with `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between retries
- [x] Decorator will automatically retry on any exception from the function

**Why:** The retry decorator wraps the entire function, so any exception from the Gemini API call triggers the retry logic. This is simpler than a manual retry loop and handles the exponential backoff automatically.

### Step 2: Implement the API call with timing
- [x] Remove the `raise NotImplementedError()` line
- [x] Record start time using `start_time = time.time()`
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Calculate duration: `duration = time.time() - start_time`

**Why:** We time the entire operation from start to finish, including retries. The timing happens inside the retry decorator, so if there are retries, the duration includes the wait times. The API call uses the exact structure specified in the rules.

### Step 3: Extract response data
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why:** We read the token counts directly from Gemini's response (never estimating). The `hasattr` check handles cases where response.text might not exist, returning empty string as the docstring requires.

### Step 4: Return the result dictionary
- [x] Build and return dict with three keys:
  ```python
  return {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why:** This matches the structure that `handler.py` expects and that the tests verify.

### Step 5: Add error handling for exhausted retries
- [ ] Wrap the entire function body in a try-except block
- [ ] Catch any exception that escapes all retry attempts
- [ ] Raise `GeminiAPIError("Failed to connect to Gemini after 3 attempts")`

**Why:** When tenacity exhausts all 3 retry attempts, it re-raises the last exception. We catch that and convert it to our custom `GeminiAPIError` that the handler knows how to present to users.

**Wait - revision needed:** Actually, the try-except needs to wrap the retry decorator's logic. Let me reconsider: The `@retry` decorator will retry automatically, and if all attempts fail, it will raise `tenacity.RetryError`. We should catch that specific error type and convert it. However, looking at the tests, they expect any exception from the API call. Let me adjust this to be simpler: just let any exception propagate and the retry happens automatically. After 3 failures, we catch and convert to `GeminiAPIError`.

**Better approach:** Add a `before_sleep` parameter to log retries (optional), or use `retry_error_callback` to convert the exception. Actually, simplest: use tenacity's `retry_error_callback` to raise our custom exception, OR wrap the whole timing+call in try-except and re-raise as `GeminiAPIError`.

**Final approach for Step 5:**
- [ ] The retry decorator handles retries automatically
- [ ] If all 3 attempts fail, tenacity raises `RetryError` 
- [ ] We can use `reraise=True` to get the original exception, then catch it
- [ ] OR: Catch `Exception` after the API call and let tenacity retry, then catch `RetryError` to convert to `GeminiAPIError`

Actually, looking at the test more carefully: it expects exactly 3 calls when there are 3 failures, then `GeminiAPIError` is raised. The simplest implementation is to use the retry decorator, and when it finishes retrying (after 3 attempts), catch the final exception and re-raise as `GeminiAPIError`.

**Clearest Step 5:**
- [x] Use `reraise=True` in the `@retry` decorator (this re-raises the original exception after retry attempts are exhausted)
- [x] Wrap the function body in try-except
- [x] Catch `Exception` after retries are exhausted
- [x] Raise `GeminiAPIError("Failed to connect to Gemini after 3 attempts")` from the caught exception

**Why:** The `reraise=True` parameter makes tenacity re-raise the original API exception after all retries fail, rather than raising a `RetryError`. We catch that and convert it to our domain-specific `GeminiAPIError`.

## Post-Implementation Testing

### Unit tests
- [ ] Run `uv run pytest tests/test_module1.py`
- [ ] Verify all tests pass (live test will be skipped)
- [ ] Check test output shows expected behavior

### Integration test  
- [ ] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [ ] Verify response is printed
- [ ] Verify usage shows real token counts > 0

### Validation check
- [ ] Run `uv run check.py`
- [ ] Verify all checks pass

### Write test report
- [ ] Quote the actual output from each test command
- [ ] Confirm all requirements are met
