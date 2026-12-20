# Module 1 Interview Answers

## Questions Covered by Module 1
- **Q1**: Walk me through your architecture (partial)
- **Q4**: What happens when the model's API fails or limits you?
- **Q5**: What data goes to the model, and should it? (partial)
- **Q7**: What does one answer cost, and how slow is it? (partial)
- **Q8**: What did you build, and how did you work? (partial)

---

## Q1: Architecture (Module 1 contribution)

FinnacleDesk uses a chat page that sends each message to `handle(message, asker)` in `handler.py`. The server handles the request and returns responses to the UI. In Module 1, I built the basic request-response flow with RAG (Retrieval-Augmented Generation) to ground AI responses in the company handbook.

**Key files:**
- `handler.py`: Contains `handle()` function that processes messages
- `gemini_client.py`: Wraps Gemini API calls with retry logic
- `handbook_search.py`: Performs vector similarity search on handbook passages

---

## Q4: API Failures and Rate Limits

The Gemini API call is handled in `gemini_client.py`. If an API request fails, the system retries up to **3 attempts** using exponential backoff, increasing the wait between retries. If all attempts fail, it raises a `GeminiAPIError` containing the final exception message, so the failure can be handled by the application.

**Key implementation:**
```python
# In gemini_client.py
max_attempts = 3
wait_seconds = 1
for attempt in range(1, max_attempts + 1):
    try:
        # API call
    except Exception as e:
        if attempt == max_attempts:
            raise GeminiAPIError(...)
        time.sleep(wait_seconds)
        wait_seconds *= 2  # Exponential backoff
```

**Data structure (from interview checklist table):**
- **Exponential backoff**: A wait that doubles each time (1s, 2s, 4s)
- **Why it matters**: Gives a busy service room to recover without overwhelming it with repeated requests

---

## Q5: Data Privacy (Module 1 contribution)

The system uses **made-up data only** for testing. API keys are stored in `.env` and never committed to git. The `asker` context is never taken from the user's message—it's provided by the system to prevent impersonation.

**Key security measures:**
- API key: `GEMINI_API_KEY` in `.env` (gitignored)
- No real employee data
- Asker identity controlled by the server, not by user input

---

## Q7: Cost and Latency (Module 1 contribution)

The system tracks API usage through Gemini's `usage_metadata`, including input tokens, output tokens and total tokens. It also measures response duration in seconds using `time.time()`.

**Example from testing:**
- Input tokens: ~1,500-2,000 per request
- Output tokens: ~50-200 per request
- Latency: ~2-5 seconds per request

**Cost calculation:**
- Gemini 3.5 Flash-Lite pricing: $0.30 per 1M input tokens, $2.50 per 1M output tokens
- Average request: ~$0.0005-0.001

---

## Q8: What I Built (Module 1)

I built the RAG system for FinnacleDesk that retrieves relevant handbook passages using vector similarity search and grounds Gemini's responses in those passages.

**What was given:**
- Handbook content in `handbook/`
- Basic project structure
- Test framework

**What I built:**
- `handler.py`: Message handling with RAG integration
- `gemini_client.py`: API client with retry logic
- `handbook_search.py`: Vector search implementation
- Integration tests in `tests/`

**Git tag:** (Check git log for Module 1 completion tag)

**Workflow:** Followed G.U.I.D.E. methodology (Goals, Understanding, Integrate, Deliver, Evaluate) with requirements, execution plan, and code generation plan documented in `guide-history/module-1/`.
