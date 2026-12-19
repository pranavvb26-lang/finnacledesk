# Requirement verification questions: Module 3b

## Q1: Staff ID matching pattern
When detecting staff IDs in messages, should we match:
- A) Only the exact pattern E followed by exactly 3 digits (E012, e012)
- B) E followed by 3 or more digits (E012, E0123)
- C) E followed by any number of digits (E1, E12, E012)
- **D) Only E followed by exactly 3 digits (recommended)** — matches the given examples and the existing data/employees.csv pattern

**Rationale:** The examples show E012/e012, and from earlier modules the employee IDs follow this exact format.

[Answer]:D

## Q2: Multiple staff IDs in one message
If a message mentions multiple different staff IDs (e.g., "Compare E012's and E015's claims"), should we:
- A) Refuse if any of them differs from the asker's ID
- **B) Refuse if any of them differs from the asker's ID (recommended)** — prevents any attempt to access other employees' data
- C) Refuse only if all of them differ from the asker's ID
- D) Other (please describe)

**Rationale:** The guardrail's purpose is to block access to other employees' information before it reaches the AI.

[Answer]:B

## Q3: LangGraph state structure
For the agent's state, should we:
- A) Use TypedDict with all fields (conversation, tools, reply, steps, etc.)
- **B) Use a simple dict updated within nodes (recommended)** — simpler and matches the return format expected by handler.py
- C) Use Pydantic model for type safety
- D) Other (please describe)

**Rationale:** The return format is already specified as a dict with specific keys. Keeping state as a dict is straightforward.

[Answer]:B

## Q4: When the model keeps asking for tools at MAX_AI_CALLS
If the model reaches 4 AI calls and still wants tools, should we:
- **A) Stop immediately and return whatever reply text the model gave so far (even if empty) (recommended)** — enforces the hard limit
- B) Make one final AI call without tools to force a text reply
- C) Return a fallback message like "I couldn't complete this request"
- D) Other (please describe)

**Rationale:** The guardrail is a hard limit. The tests show the reply can be empty when stopping at the limit.

[Answer]:A

## Q5: Tool call error handling
If a tool call fails (e.g., the MCP server returns an error), should we:
- **A) Pass the error to the model in the tool result, let it decide what to say (recommended)** — the model can explain the failure to the user
- B) Stop the agent immediately with an error
- C) Retry the tool call once
- D) Other (please describe)

**Rationale:** Gemini expects tool results (success or error) in the next message. The model can handle the error gracefully.

[Answer]:A

## Q6: Steps ordering
The steps list should contain:
- **A) ai_step() after each AI call, tool_step() after each tool call, in time order (recommended)** — matches "in the order they happened"
- B) All ai_step() entries first, then all tool_step() entries
- C) Grouped by iteration (ai, then its tools, then next ai)
- D) Other (please describe)

**Rationale:** The requirement says "in the order they happened" and the test expects `["ai", "tool", "ai"]`.

[Answer]:A

---

## Assumptions

1. **Case-insensitive matching:** Staff IDs can be written in any case (E012, e012, E012) and all count as the same ID.

2. **LangGraph version:** We're using langgraph 1.2.16 as pinned. The StateGraph API for this version uses `add_node`, `add_edge`, and `add_conditional_edges`.

3. **Conversation starts fresh:** Each message starts a new conversation with just the user's text. No history from earlier messages is kept (the prompt says conversation memory is not in this module).

4. **Tool results format:** The `call_tool()` helper returns Python data (dict or list), not JSON strings. We collect these as-is for the tool_results list.

5. **Initial message role:** The conversation starts with a single Content object with role="user" and the employee's text.

6. **No streaming:** The agent runs to completion and returns the final result. No intermediate updates are sent to the user.
