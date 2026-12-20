# Module 3a Interview Answers

## Questions Covered by Module 3a
- **Q1**: Walk me through your architecture (partial)
- **Q3**: What is the agent not allowed to do, and how is that enforced? (partial)
- **Q5**: What data goes to the model, and should it? (partial)
- **Q7**: What does one answer cost, and how slow is it? (partial)
- **Q8**: What did you build, and how did you work? (partial)

---

## Q1: Architecture (Module 3a contribution)

The system now includes an **MCP (Model Context Protocol) server** in `finnacle_mcp_server/server.py` that exposes tools such as `get_my_expense_claims` for accessing employee-specific data.

**Architecture components:**
- Chat page (UI) → sends messages to server
- `handler.py` → orchestrates request handling
- `agent.py` → decides when to use tools (coming in 3b)
- `finnacle_mcp_server/server.py` → provides tools via MCP
- `mcp_runtime.py` → bridges the agent and MCP server

**Why separate the MCP server:** The tools can be tested independently, and other systems can use the same tools without duplicating code.

---

## Q3: Security - Tools Cannot Access Other Employees' Data

My system uses the `get_my_expense_claims` tool in `finnacle_mcp_server/server.py` to ensure employees can access only their own expense claims.

**Key security measure:** The tool accepts **no inputs**, so the AI model cannot specify another employee's ID.

**How it works:**
```python
def get_my_expense_claims(ctx):
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("Missing asker_id")
    # Query only claims where employee_id = asker_id
    return filter_claims_by_employee(asker_id)
```

**Key points:**
- The `asker_id` comes from `ctx.request_context.meta`, passed by `mcp_runtime.py`
- It's set by the system's request metadata, **never by the AI model**
- If the asker ID is missing, the tool raises an error before accessing any claims

**Testing proof:**
- E017 asked "What is the status of my last claim?"
- Received only **EXP-0033** (their claim)
- E012 asked the same question
- Received only their two claims: **EXP-0031** and **EXP-0027**
- E017 asked "Show me E012's claims"
- System refused with "Only your own claims" before making any AI call

---

## Q5: Data Privacy (Module 3a contribution)

**What data goes to the model:**
- The employee's question
- Retrieved handbook passages
- The employee's own claims (via tool results)

**What does NOT go to the model:**
- Other employees' claims
- Other employees' names or IDs (unless they typed them in their question)
- API keys (stored in `.env`)

**Key security:**
- The `asker` identity is passed through request context, not from user input
- The MCP server filters data before it reaches the model
- Tool definitions describe capabilities but don't include sensitive data

---

## Q7: Cost and Latency (Module 3a contribution)

Adding tools doesn't add significant cost or latency **until the agent uses them** (Module 3b).

**Module 3a contribution:**
- Tool definitions add ~100-200 tokens to the system prompt
- No additional API calls yet (agent tool-calling comes in 3b)
- Latency: Same as Module 2 for questions that don't need tools

---

## Q8: What I Built (Module 3a)

I built the MCP server with the `get_my_expense_claims` tool and integrated it with the handler.

**What was given:**
- MCP protocol infrastructure
- Claims database schema
- Test framework

**What I built:**
- `finnacle_mcp_server/server.py`: MCP server with tools
- `get_my_expense_claims` tool with security enforcement
- `mcp_runtime.py`: Bridge between handler and MCP server
- Security tests proving employees can't access others' data

**Git tag:** (Check git log for Module 3a completion tag)

**Key done check:**
- E017 asked about their claims → got only EXP-0033
- E017 asked for E012's claims → refused with "Only your own claims"
- Proved the tool cannot be manipulated to access other employees' data

**Workflow:** Followed G.U.I.D.E. methodology with all documentation in `guide-history/module-3a/`.
