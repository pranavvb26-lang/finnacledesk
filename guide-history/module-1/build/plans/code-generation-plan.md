# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Add retry decorator to function
- [ ] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above the function definition (below the `@traceable` line)
- [ ] This handles retries automatically: first attempt immediate, then exponential backoff before attempts 2 and 3

### Step 2: Capture start time
- [ ] Add `start_time = time.time()` at the very beginning of the function body
- [ ] This measures the total duration including all retry attempts

### Step 3: Create Gemini client
- [ ] Add `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [ ] This creates the client once per function call, reused across retries

### Step 4: Make the API call
- [ ] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [ ] This sends the message with the system instruction to Gemini

### Step 5: Extract reply text
- [ ] Add `reply = response.text`
- [ ] Trust that the response has a `.text` attribute (per API contract)

### Step 6: Extract token counts
- [ ] Add `usage = response.usage_metadata`
- [ ] Create token dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

### Step 7: Calculate duration
- [ ] Add `duration = time.time() - start_time`
- [ ] This gives the total seconds including retries

### Step 8: Return result dict
- [ ] Return dict with three keys: `reply`, `usage_metadata` (the token dict from step 6), and `duration`

### Step 9: Wrap retries to raise GeminiAPIError
- [ ] Since tenacity re-raises the last exception after retries are exhausted, wrap the entire retry block to catch that and raise `GeminiAPIError` instead
- [ ] Actually, simpler approach: use tenacity's `retry_error_callback` or just let the decorator handle retries and add a try-except around the entire function body to convert the final exception to `GeminiAPIError`

**Revised approach for error handling:**
- [ ] The `@retry` decorator will handle the retries automatically
- [ ] If all retries fail, tenacity raises the last exception
- [ ] Wrap the call in try-except to catch any exception after retries and raise `GeminiAPIError` with the error message

## Code Structure

```python
@traceable(...)
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""
    start_time = time.time()
    
    try:
        # Create client
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        # Make API call
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction)
        )
        
        # Extract data
        reply = response.text
        usage = response.usage_metadata
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Return result
        return {
            "reply": reply,
            "usage_metadata": {
                "input_tokens": usage.prompt_token_count,
                "output_tokens": usage.candidates_token_count,
                "total_tokens": usage.total_token_count
            },
            "duration": duration
        }
    except Exception as e:
        raise GeminiAPIError(f"Gemini API failed after 3 attempts: {str(e)}")
```

**Wait, issue:** If we put the try-except inside the decorated function, it will catch exceptions on the first attempt and immediately raise GeminiAPIError, preventing retries.

**Corrected approach:**
- The retry decorator needs to be able to see the exceptions to retry them
- So the try-except should NOT wrap the API call itself
- Instead, let the retry decorator do its job, and if it exhausts retries, tenacity will raise `tenacity.RetryError`
- Catch `RetryError` and convert it to `GeminiAPIError`

**Actually, simpler:** Looking at the tests, they raise `RuntimeError` and expect retries. The decorator will retry on any exception. After 3 failures, it re-raises the last exception. We need to catch that final exception outside the decorated function... but we can't do that without changing the caller.

**Final approach:** Use tenacity's `retry_error_callback` or just wrap the sensitive code and let exceptions bubble up for retry, then catch after all retries:

Actually, looking more carefully: the `@retry` decorator will automatically retry. If all attempts fail, it raises the **original exception**. So we need a wrapper.

**Simplest correct approach:**
```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def _call_gemini_with_retry(client, message_text, system_instruction):
    # Just the API call, will be retried
    return client.models.generate_content(...)

def call_gemini(message_text, system_instruction):
    start_time = time.time()
    try:
        client = genai.Client(...)
        response = _call_gemini_with_retry(client, message_text, system_instruction)
        # extract and return
    except Exception as e:
        raise GeminiAPIError(...)
```

But this requires a helper function. Let me check if there's a cleaner way...

**Best approach:** Put `@retry` on the main function, and it will retry the whole function body. After exhausting retries, it raises the last exception. We catch that exception at the caller level (handler.py already does this) or... 

Actually, **re-reading the tests**: they expect `call_gemini` to raise `GeminiAPIError` after retries fail. So we need to convert the exception.

**Final correct approach:**
```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)
```
With `reraise=True`, after retries fail, it raises the original exception. We wrap the call internally:

```python
@traceable(...)
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def make_call():
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        return client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction)
        )
    
    try:
        response = make_call()
        reply = response.text
        usage = response.usage_metadata
        duration = time.time() - start_time
        
        return {
            "reply": reply,
            "usage_metadata": {
                "input_tokens": usage.prompt_token_count,
                "output_tokens": usage.candidates_token_count,
                "total_tokens": usage.total_token_count
            },
            "duration": duration
        }
    except Exception as e:
        raise GeminiAPIError(f"Gemini API failed after 3 attempts: {str(e)}")
```

This is clean: the inner function with @retry handles retries, the outer try-except converts final failures to GeminiAPIError.

## Final Step Checklist

### Step 1: Define inner retry function
- [x] Inside `call_gemini`, define nested function `make_call()` with `@retry` decorator

### Step 2: Capture start time
- [x] Add `start_time = time.time()` before try block

### Step 3: Try-except wrapper
- [x] Wrap the call to `make_call()` and result processing in try-except
- [x] Catch any `Exception` and raise `GeminiAPIError` with descriptive message

### Step 4: Create client and call in inner function
- [x] In `make_call()`: create client and return the generate_content result

### Step 5: Extract and return results
- [x] Extract reply, usage_metadata, calculate duration, return dict

## Verification After Implementation
- [x] Run `uv run pytest tests/test_module1.py` - all should pass
- [x] Check that exactly 3 calls are made when all fail (test verifies this)
- [x] Check that retries happen on failure (test verifies this)
