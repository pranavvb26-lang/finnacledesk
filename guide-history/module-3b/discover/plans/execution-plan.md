# Execution plan: Module 3b

## Files to change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)` to check for staff IDs in the message.

**How:** Use a regex pattern `r'\bE\d{3}\b'` (case-insensitive) to find all staff IDs in the text. Convert both found IDs and the asker's ID to uppercase for comparison. If any found ID differs from the asker's ID, return `{"title": "...", "reason": "..."}`. Otherwise return None.

**Order:** First, because it's simpler and the agent depends on it being in place.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)` to build a LangGraph StateGraph with model and tool steps.

**How:**
- Create state dict with: conversation (list of Content objects), tools (list from list_tools), ai_calls (int), steps (list), tool_results (list), input_tokens, output_tokens, total_tokens, reply (str).
- **Model step:** Call call_model with conversation and tools. Append the returned content to conversation. Increment ai_calls. Add tokens. Append ai_step. If there's text, store it as reply. Return the updated state.
- **Tool step:** For each tool call from the last model message, call call_tool and collect results. Build tool_reply message and append to conversation. Append tool_step for each. Return the updated state.
- **Routing edge:** After model step, if there are tool_calls and ai_calls < MAX_AI_CALLS, go to tool step. Otherwise END. After tool step, always go back to model step.
- Compile the graph and invoke it with initial state. Return the final state's reply, steps, tokens and tool_results.

**Order:** Second, after the guard.

## Tests to run

1. `uv run pytest tests/test_module3b.py` — all 7 locked tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — should refuse with no AI/tool call
5. `uv run check.py` — all checks must pass

## What we will NOT do

- **Conversation memory:** Each message is independent. No history from earlier messages is kept between calls.
- **Questions back to the user:** If the agent can't answer, it just says so. No interactive clarification loop.
- **YAML allow-list:** No configuration file for which employees can access whose data. The guard blocks all cross-employee queries.
- **Streaming responses:** The agent runs to completion and returns the final answer all at once.
- **Custom tools beyond MCP:** Only use the tools the MCP server provides (search_handbook and get_my_expense_claims).
- **Retry logic for failed tool calls:** If a tool fails, the error is passed to the model; no automatic retry.

These features are in the full production build that the facilitator demonstrates, but they're outside this module's scope.
