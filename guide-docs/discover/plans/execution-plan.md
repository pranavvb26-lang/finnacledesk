# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
**What:** Fill in the body of the `call_gemini()` function (lines after the docstring, before the final line)

**Changes:**
1. Add timing measurement (start time before the retry decorator activates)
2. Create the `genai.Client` with the API key from environment
3. Call `client.models.generate_content()` with the correct parameters
4. Extract the reply text from `response.text`
5. Extract token counts from `response.usage_metadata`
6. Calculate duration
7. Return the structured dict with reply, usage_metadata, and duration
8. Add retry decorator with the specified parameters

**Why:** This is the only missing piece; everything else already works

### 2. No other files change
The locked test file `tests/test_module1.py` and the given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) remain unchanged.

## Tests to Run

### Unit tests
```bash
uv run pytest tests/test_module1.py
```
Expected: All tests pass except the `@pytest.mark.live` test (which is skipped by default)

### Integration test via CLI
```bash
uv run ask.py "What is FinnacleDesk?" --as E012
```
Expected: JSON response with a reply, steps showing "Asked Gemini", and usage showing real token counts (all greater than zero)

### Full system check
```bash
uv run check.py
```
Expected: All 7 checks pass

### Integration test via HTTP (manual check for student)
```bash
curl -X POST http://127.0.0.1:8000/api/chat -H "Content-Type: application/json" -d '{"message":"Hello","employee_id":"E012","history":[],"image":null,"image_mime":null}'
```
Expected: JSON response with reply, steps, and usage

## What I Will NOT Do

- **Not** modify any other files (handler, main, ask, check, ui, locked tests)
- **Not** add error handling beyond what's required (the retry handles failures; successful responses are trusted)
- **Not** add logging inside `call_gemini()` (handler.py already logs)
- **Not** create a global client (create it inside the function)
- **Not** add input validation (trust the caller to provide valid parameters)
- **Not** add extra features like caching, rate limiting, or cost tracking (future modules)

## Implementation Order

1. **First:** Add the retry decorator to the function signature
2. **Second:** Measure start time and create the client
3. **Third:** Make the API call with correct parameters  
4. **Fourth:** Extract reply text and token counts from response
5. **Fifth:** Calculate duration and return the result dict
6. **Finally:** Test with the three commands above

## Estimated Scope

This is a single unit of work: implementing one function body, approximately 20 lines of code. The implementation is straightforward because the requirements are clear and the test suite provides immediate feedback.
