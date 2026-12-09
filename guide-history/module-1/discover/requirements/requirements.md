# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini()` to reliably communicate with Google's Gemini API, handling transient failures with automatic retries and accurately reporting token usage for cost tracking.

## Functional Requirements

### FR1: Gemini API Integration
Call the Gemini API using the Google GenAI library with the specified model, message text, and system instruction. The function must:
- Create a client with the API key from environment variable `GEMINI_API_KEY`
- Use `genai.Client().models.generate_content()` with:
  - `model=MODEL_NAME` (gemini-3.5-flash-lite)
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the help desk persona)
- Return the response text, even if empty

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct API parameters are passed.

### FR2: Accurate Token Reporting
Extract and return the real token counts from Gemini's response, never estimating or inventing values. The function must read three counts from `response.usage_metadata`:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`  
- `total_token_count` → returned as `total_tokens`

These counts drive LangSmith cost tracking, so accuracy is critical.

**Test:** `test_it_returns_the_real_token_counts` verifies the token counts come from the response.

### FR3: Automatic Retry with Exponential Backoff
Retry failed API calls automatically, up to 3 attempts total, with increasing wait times between attempts:
- Use tenacity's `@retry` decorator with:
  - `stop_after_attempt(3)` - maximum 3 attempts total
  - `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between retries
- Retry on any exception raised by `generate_content()`
- After 3 failed attempts, raise `GeminiAPIError` with message: "Failed to connect to Gemini after 3 attempts"

**Test:** `test_a_failure_is_retried` verifies a single failure is retried, and `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts occur before raising the error.

### FR4: Duration Tracking
Measure and return the total elapsed time for the API call, including all retry attempts and wait times. This represents the actual time an employee waits for their answer.
- Start timing before the first attempt
- Stop timing after receiving a successful response
- Return duration in seconds as a float

**Test:** `test_it_reports_how_long_the_call_took` verifies a duration value is returned.

### FR5: Return Format
Return a dictionary with three keys:
```python
{
    "reply": str,              # Response text from Gemini, or "" if none
    "usage_metadata": {        # Token counts from response
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float          # Seconds elapsed including retries
}
```

**Test:** All tests verify this structure is returned correctly.

## Guardrails

### G1: API Key Security
The API key must never be exposed:
- Read only from the `GEMINI_API_KEY` environment variable (loaded from `.env`)
- Never print, log, or write the key to any file
- Never include the key in error messages or return values

**Enforcement:** Code review before commit. Automated check at Finish stage scans staged files for key patterns.

### G2: Preserve Given Code
The existing infrastructure must not be modified:
- Keep the `@traceable` decorator exactly as written (LangSmith integration depends on it)
- Do not change `MODEL_NAME`, `GeminiAPIError`, imports, or library versions
- Only implement the body of `call_gemini()` function
- Do not modify `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`

**Enforcement:** Code review verifies only `gemini_client.py` is modified (except optional new test files).

### G3: No Invented Data
Token counts and durations must reflect actual API behavior:
- Never estimate, calculate, or invent token counts - always read from `response.usage_metadata`
- Duration must be measured, not estimated
- Empty responses return `""`, not placeholder text

**Enforcement:** Test `test_it_returns_the_real_token_counts` explicitly checks this requirement.

## Testing Strategy

**Unit tests** (`tests/test_module1.py`):
- Use `FakeClient` to simulate Gemini without requiring an API key
- Test success case, retry behavior, error handling, parameter passing
- All tests except `test_live_gemini_answers` run in CI

**Integration test** (`uv run ask.py`):
- Calls real Gemini API with actual API key
- Verifies end-to-end flow through handler
- Confirms real token counts are non-zero

**Validation** (`uv run check.py`):
- Automated checks for setup and configuration
- Verifies module passes all requirements

Success criteria: All unit tests pass, integration test returns a valid response with token counts > 0, and check.py passes all checks.
