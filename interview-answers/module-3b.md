# Module 3b Interview Answers

## Questions Covered by Module 3b
- **Q1**: Walk me through your architecture (partial)
- **Q3**: What is the agent not allowed to do, and how is that enforced? (partial)
- **Q6**: Which data structure or algorithm does your system rely on, and why?
- **Q7**: What does one answer cost, and how slow is it? (partial)
- **Q8**: What did you build, and how did you work? (partial)

---

## Q1: Architecture (Module 3b contribution)

The system now includes an **agent** in `agent.py` that decides when to call tools. The agent uses a structured graph pattern:
- **Model step**: Gemini decides if it needs a tool
- **Tool step**: Execute the requested tool
- **Guard step**: Check limits before allowing another call

**Why this architecture:** The agent can answer questions that require real-time data (like claim status) while preventing infinite loops and excessive API calls.

---

## Q3: Security - Call Limits

The agent is not allowed to make **more than 4 AI calls** in a single request.

**How it's enforced:**
```python
# In agent.py
MAX_CALLS = 4
if call_count >= MAX_CALLS:
    return {
        "reply": "I've reached my limit...",
        "limited": True
    }
```

**Why this matters:**
- Prevents infinite loops (agent calling tools repeatedly)
- Controls cost (each call costs tokens)
- Ensures reasonable response time

**Testing proof:**
- Normal questions use 1-2 calls
- Complex questions use 2-3 calls
- If the limit is hit, the user gets a clear message

**Data structure (from interview checklist):**
- **Graph**: A model step, a tool step, and an edge that checks the limits
- **Why it matters**: The path is fixed and testable; it can't loop forever

---

## Q3: Security - Guard Against Prompt Injection

The guard uses **pattern matching on staff IDs before any AI call** to prevent employees from accessing others' data through clever prompting.

**Implementation:**
```python
# In agent.py or handler.py
EMPLOYEE_ID_PATTERN = re.compile(r'\bE\d{3,4}\b')
def check_guard(message, asker_id):
    found_ids = EMPLOYEE_ID_PATTERN.findall(message)
    for emp_id in found_ids:
        if emp_id != asker_id:
            return {
                "refusal": {
                    "title": "Only your own claims",
                    "message": "..."
                }
            }
```

**Key security:**
- Guard runs **before any AI call**, so no wording can bypass it
- Uses regex pattern match (deterministic, not AI-dependent)
- Returns refusal immediately without consuming API quota

**Data structure (from interview checklist):**
- **Pattern match**: A regex on staff IDs, before any AI call
- **Why it matters**: No wording can reach the model with someone else's ID

---

## Q6: Data Structures and Algorithms (Module 3b)

### Agent Graph
**What it is:** A graph with:
- Model step → Tool step → Guard → Model step (loop up to MAX_CALLS)
- Explicit edges with conditions

**Why it matters:** The path is fixed and testable; it can't loop forever

### Guard Pattern Match
**What it is:** Regex pattern `r'\bE\d{3,4}\b'` to find employee IDs

**Why it matters:** Deterministic check before any AI call; prevents prompt injection

---

## Q7: Cost and Latency (Module 3b contribution)

Questions that use tools require **2-3 AI calls** instead of 1:
1. First call: Gemini decides it needs to use a tool
2. Tool execution (no API call, but database access)
3. Second call: Gemini uses the tool result to answer

**Example from testing:**
- Question: "What is the status of my last claim?"
- Call 1: ~1,200 input tokens (decides to use `get_my_expense_claims`)
- Tool execution: Returns claim data
- Call 2: ~1,500 input tokens (includes tool result)
- Total: ~2,700 input tokens, ~100-150 output tokens
- Latency: ~6-8 seconds total

**Why Module 3b needs 2-3 AI calls:** The model must first decide which tool to use, execute it, then use the result to formulate an answer. This is the standard agent pattern.

---

## Q8: What I Built (Module 3b)

I built the agent loop with tool-calling capability and security guards.

**What was given:**
- MCP server from Module 3a
- Tool definitions
- Test framework

**What I built:**
- `agent.py`: Agent loop with model → tool → guard cycle
- Call limit enforcement (MAX_CALLS = 4)
- Guard against accessing other employees' IDs
- Integration between agent and MCP runtime
- Tests proving the agent stops at limits and enforces security

**Git tag:** (Check git log for Module 3b completion tag)

**Key done checks:**
- Asked "What is the status of my last claim?" → Agent called tool, returned correct claim
- Asked with another employee's ID → Refused before any AI call
- Verified call count stays under limit

**Workflow:** Followed G.U.I.D.E. methodology with all documentation in `guide-history/module-3b/`.
