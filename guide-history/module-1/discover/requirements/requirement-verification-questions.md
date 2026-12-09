# Requirement Verification Questions - Module 1

## Question 1: Empty reply handling
If Gemini returns a response but with no text content (empty string), should we:

**A. Return the empty string as-is** ✓ *Recommended*  
Let the handler decide what to do with an empty reply.

**B. Raise GeminiAPIError**  
Treat it as a failure and retry.

**C. Return a placeholder message**  
Replace empty with "No response available."

**D. Other (please describe)**

**Why A:** The docstring says to return `""` if there is no text. This keeps `call_gemini()` simple and lets `handler.py` handle the presentation logic.

[Answer]: A

---

## Question 2: Duration measurement across retries
The function must return the total duration. Should this include:

**A. Only successful call time** 
Time from the successful attempt only.

**B. All attempts including wait times** ✓ *Recommended*  
Total elapsed time from first attempt to final response.

**C. Only API call time, excluding retry waits**  
Sum of actual network request durations.

**D. Other (please describe)**

**Why B:** From a user perspective, "how long did this take" means total elapsed time including retries and waits. This is what matters for the help desk experience.

[Answer]: B

---

## Question 3: Which exceptions should trigger retries?
Gemini can fail in several ways. Should we retry on:

**A. All exceptions** ✓ *Recommended*  
Any error triggers retry logic (RuntimeError, network errors, etc.).

**B. Only specific Google API errors**  
Check error types and only retry on 503, rate limits, etc.

**C. No automatic detection - retry everything that isn't a success**  
Let tenacity handle any exception from generate_content().

**D. Other (please describe)**

**Why A/C:** The tests use `RuntimeError` to simulate failures. The simplest approach is to let tenacity's retry decorator catch any exception from the API call, which covers transient failures without needing to inspect error types.

[Answer]: A

---

## Question 4: GeminiAPIError message after exhausting retries
When all 3 attempts fail, the error message should be:

**A. Generic: "Failed to connect to Gemini after 3 attempts"** ✓ *Recommended*  
Simple, doesn't expose internal details.

**B. Include the last exception's message**  
Show what actually went wrong: "Failed after 3 attempts: 503 overloaded"

**C. Just "API Error"**  
Minimal message.

**D. Other (please describe)**

**Why A:** The handler shows a generic message to employees anyway. A clear but simple error message is enough for logging, and doesn't risk leaking sensitive details.

[Answer]: A

---

## Question 5: Logging during retries
Should `call_gemini()` log retry attempts?

**A. No logging** ✓ *Recommended*  
Keep the function simple; tenacity can log retries if needed.

**B. Log each retry attempt**  
Use logger.warning() to record each failure and retry.

**C. Log only final failure**  
Log when raising GeminiAPIError.

**D. Other (please describe)**

**Why A:** The function already has `@traceable` for LangSmith monitoring. Adding more logging can be done later if debugging requires it. Keep it simple for now.

[Answer]: A

---

## Assumptions

1. **API Key is always present:** The function assumes `os.getenv("GEMINI_API_KEY")` returns a valid key. If missing, `genai.Client()` will handle the error.

2. **Model name is correct:** `MODEL_NAME = "gemini-3.5-flash-lite"` is defined and valid. No validation needed.

3. **System instruction is a string:** The caller passes a valid string for `system_instruction`. No type checking needed.

4. **Response structure is consistent:** Gemini's response always has `usage_metadata` with the three token count fields, and a `.text` attribute.

5. **Tenacity is configured via decorator:** We'll use `@retry` decorator from tenacity rather than manual retry loops, following the hint in the rules.

6. **Wait times match test expectations:** `wait_exponential(multiplier=1, min=1, max=4)` gives waits of approximately 1s, 2s (capped at 4s for a potential 3rd retry).
