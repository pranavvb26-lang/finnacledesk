# Requirements: Module 1 - The Gemini Call

## Goal

Implement the `call_gemini()` function so FinnacleDesk can reliably ask Gemini AI for answers and accurately report the cost of each conversation.

The function must handle temporary failures gracefully (retry with backoff), return the exact token counts that Gemini charges, and measure how long each request takes.

## Functional Requirements

### FR1: Make the API call correctly
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` with:
- Model: `MODEL_NAME` (already defined as `"gemini-3.5-flash-lite"`)
- Contents: the `message_text` parameter
- Config: `types.GenerateContentConfig(system_instruction=system_instruction)`

Extract the reply text from `response.text`.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct parameters are sent.

### FR2: Return accurate token counts
Read the token counts from the response's `usage_metadata` field:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`
- `total_token_count` → returned as `total_tokens`

Never estimate or invent these numbers. LangSmith uses them to calculate the cost of each conversation.

**Test:** `test_it_returns_the_real_token_counts` verifies the token counts come from the response.

### FR3: Measure call duration
Measure the time from start to finish of the entire operation (including all retries), in seconds as a float.

**Test:** `test_it_reports_how_long_the_call_took` verifies duration is a non-negative number.

### FR4: Retry on failure with exponential backoff
If the API call raises an exception:
- Try again, up to 3 attempts total
- Wait before each retry (not before the first attempt): 1 second before attempt 2, up to 4 seconds before attempt 3 (exponential backoff with multiplier=1, min=1, max=4)
- If all 3 attempts fail, raise `GeminiAPIError` with a message that includes the underlying exception's error text

Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` verifies a single failure is retried and succeeds. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before giving up.

### FR5: Return structured result
Return a dict with these keys:
- `reply`: the answer text (string, empty if none)
- `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens` (all integers)
- `duration`: seconds the operation took (float)

**Test:** `test_it_returns_the_answer` and other tests verify this structure.

## Guardrails

### G1: API key security
The API key must never appear in:
- Log output
- Error messages
- Any file except `.env`
- Test output or terminal prints

The key is read once from `os.getenv("GEMINI_API_KEY")` when creating the client. The given `load_dotenv()` at module level loads it from `.env`.

**How enforced:** The code reads the key only via `os.getenv()`, and no logging or printing occurs within `call_gemini()`. The Finish stage includes a grep check for accidentally committed keys.

**Test:** Manual inspection during code review and the final key-check grep command.

### G2: Preserve tracing
The given `@traceable` decorator above the function must remain unchanged. This sends each call to LangSmith with its model, tokens, and cost for observability.

**How enforced:** The existing decorator line stays in place; only the function body changes.

**Test:** Visual inspection that the decorator line is unmodified.

### G3: Don't modify locked files
The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) must not change. Only `gemini_client.py` is modified (the function body only).

**How enforced:** Code review before committing.

**Test:** `git diff` shows only `gemini_client.py` changed (or a new test file if added).

## Summary

This is a small, focused change: fill in one function body (about 20 lines) to call an API, retry on failure, and return the result with accurate metadata. The surrounding infrastructure (handler, server, tests) already works. Success means the tests pass, `ask.py` gets real answers with real token counts, and `check.py` confirms everything works end-to-end.
