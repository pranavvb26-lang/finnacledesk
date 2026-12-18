# Requirements Verification Questions - Module 1

## Assumptions

Before asking questions, here are my assumptions based on the code I've read:

1. **Timing measurement**: I'll measure the duration of the entire operation including all retries, not just the final successful call
2. **Empty response handling**: If Gemini returns a response but with no text content, I'll return an empty string "" rather than raising an error
3. **Exception types to retry**: I'll retry on any exception that occurs during the API call (network errors, rate limits, timeouts, etc.)
4. **Client creation**: I'll create a new `genai.Client` instance inside the function each time it's called (not reusing a global client)
5. **System instruction format**: The system_instruction parameter will be passed as-is to `GenerateContentConfig`, trusting the caller to provide it in the correct format

---

## Questions

### Question 1: Error message content
When all 3 retry attempts fail and we raise `GeminiAPIError`, what should the error message contain?

**Options:**
- A. A generic message like "Gemini API failed after 3 attempts"
- B. Include the last exception's error message, e.g., "Gemini API failed after 3 attempts: 503 Service Unavailable"
- C. Just the original exception's message without mentioning retry count
- D. Other (please describe)

**Recommended:** B - Including the underlying error helps with debugging while still being concise

[Answer]:B — Include the last exception's error message along with the retry count.

---

### Question 2: Token count handling when response has no usage_metadata
What should happen if Gemini returns a successful response but the `usage_metadata` field is missing or incomplete?

**Options:**
- A. Raise an exception since we can't report accurate costs
- B. Return zeros for the missing token counts
- C. Trust that Gemini always provides this field (the tests assume it exists)
- D. Other (please describe)

**Recommended:** C - The tests and docstring assume this field exists, and in practice Gemini always includes it

[Answer]:C — Trust that Gemini provides usage_metadata as expected by the API contract and tests.

---

### Question 3: Response text extraction
The test expects `result["reply"]` to equal the response's `.text` attribute. Should I handle cases where `.text` might not exist?

**Options:**
- A. Always access `.text` directly (trust it exists)
- B. Use `getattr(response, "text", "")` to safely default to empty string
- C. Check if the response has candidates and extract text from candidates[0]
- D. Other (please describe)

**Recommended:** A - The tests directly use `response.text`, suggesting this is the standard API contract

[Answer]:A — Access response.text directly, as this is the standard API contract.

---

### Question 4: Retry behavior specifics
Should the exponential backoff wait happen before each retry attempt, or only between attempts?

**Options:**
- A. Wait before each attempt (including the first one)
- B. No wait before first attempt, then wait before retries 2 and 3
- C. Wait after each failed attempt, so attempt 1 → wait → attempt 2 → wait → attempt 3
- D. Other (please describe)

**Recommended:** B - Standard retry pattern: try immediately, then wait if it fails before retrying

[Answer]:B — No wait before the first attempt. Apply exponential backoff only before retry attempts 2 and 3.

---

### Question 5: Logging during retries
Should the function log retry attempts, or stay silent and only let the caller (handler.py) log?

**Options:**
- A. Log each retry attempt at INFO level
- B. Log each retry attempt at WARNING or ERROR level
- C. Don't log retries; let the handler log the final result
- D. Other (please describe)

**Recommended:** C - The handler already logs the results, and the module has a logger configured but isn't using it in the given code

[Answer]:C — Don't log retries inside this function. Let handler.py handle logging.

---

### Question 6: Client initialization
Should I create the `genai.Client` once at the start of the function, or create it fresh for each retry attempt?

**Options:**
- A. Create once at the start, reuse for all retry attempts
- B. Create a new client for each retry attempt
- C. Create a module-level global client (outside the function)
- D. Other (please describe)

**Recommended:** A - More efficient, and connection/client issues would likely affect all attempts anyway

[Answer]:A — Initialize genai.Client once at the start of the function and reuse it across all retry attempts.

---

