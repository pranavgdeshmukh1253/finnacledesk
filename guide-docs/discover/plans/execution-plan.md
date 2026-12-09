# Execution Plan - Module 1

## Summary
Implement the body of `call_gemini()` in `gemini_client.py`. This is a single focused change: add retry logic and API call mechanics to an empty function that already has its signature, imports, and tracing decorator in place.

## Files to Modify

### `gemini_client.py` - ONLY file changed
**Current state:** Function `call_gemini()` raises `NotImplementedError`

**Changes:**
1. Add `@retry` decorator from tenacity above the function (below `@traceable`)
   - Configure: `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`
   - This retries any exception from the API call

2. Implement function body:
   - Start timing with `time.time()`
   - Create Gemini client with API key from environment
   - Call `generate_content()` with model, message, and system instruction config
   - Extract token counts from `response.usage_metadata`
   - Calculate elapsed duration
   - Return dict with `reply`, `usage_metadata`, `duration`

3. Add error handling:
   - If retries exhausted, tenacity re-raises last exception
   - Catch that and raise `GeminiAPIError("Failed to connect to Gemini after 3 attempts")`

**Lines changed:** Approximately 20-25 lines added to replace the single `raise NotImplementedError()` line

## Files NOT Modified
- `handler.py` - already calls `call_gemini()` correctly
- `main.py`, `ask.py`, `check.py` - support scripts, working as-is
- `ui/` - frontend, working as-is  
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependencies already correct
- `.env` - API key already configured

## Tests

### Unit tests (no API key needed)
Run `uv run pytest tests/test_module1.py` to verify:
- Basic call returns reply and tokens ✓
- Token counts come from response ✓
- Correct parameters sent to API ✓
- Duration is reported ✓
- Single failure triggers retry ✓
- Three failures raise GeminiAPIError ✓
- Live test skipped (requires `RUN_LIVE=1`) ✓

### Integration test (requires API key)
Run `uv run ask.py "What is FinnacleDesk?" --as E012` to verify:
- Full flow through handler works
- Real Gemini returns actual response
- Token counts are real positive integers
- Output displays usage correctly

### Validation
Run `uv run check.py` to verify setup and configuration.

## What We Will NOT Do
- No changes to retry parameters beyond what's specified
- No additional logging beyond what `@traceable` provides
- No validation of API key format (let genai.Client handle it)
- No custom exception types beyond using `GeminiAPIError`
- No optimization or caching of responses
- No handling of conversation history (Module 1 is single-turn only)
- No image support (handler already rejects images)
- No new test files (existing tests are comprehensive)

## Estimated Scope
One small unit of work: implement one function body (~20 lines of straightforward API call + retry logic).
