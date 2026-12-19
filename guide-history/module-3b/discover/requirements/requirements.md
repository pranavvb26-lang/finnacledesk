# Requirements: Module 3b — The guard and the agent

## Goal
Build an AI agent that uses tools to answer employee questions, with two code-enforced guardrails: refuse questions about other employees' data before any AI call, and stop after 4 AI calls to prevent runaway costs.

## Functional requirements

### FR1: Guard against other employees' data
**What:** The guard checks every incoming message for staff IDs (pattern: E followed by 3 digits, case-insensitive). If the message contains any staff ID other than the asker's own ID, refuse immediately with a title and reason.

**Why:** A prompt-only rule can be bypassed by social engineering. This guardrail enforces privacy in code before any data reaches the AI model.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal. The response steps show only `["refusal"]`, proving no AI call and no tool call happened.

### FR2: Accept the asker's own ID or no ID
**What:** Messages that mention no staff ID, or only the asker's own ID (case-insensitive), pass the guard and proceed to the agent.

**Why:** Employees should be able to ask about their own data.

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` succeeds and mentions EXP-0033 (E017's claim). `uv run ask.py "Show me E017's claims" --as E017` also succeeds.

### FR3: AI agent loop with tool calls
**What:** The agent runs a loop: (1) call the AI model with the conversation so far; (2) if the model asks for tools, call each tool and add results to the conversation, then go back to step 1; (3) if the model replies with text, return that reply and stop.

**Why:** The AI model decides which tools to use and when. This is the core of an agentic system.

**Test:** `uv run ask.py "What is my meal limit?" --as E012` calls the model, the model asks for `search_handbook`, the tool runs, the model is called again with the results, and the model cites FIN-001 in its reply. The test `test_the_agent_calls_the_tool_then_answers` confirms `ai_calls == 2` and that the tool returned E017's claim.

### FR4: Stop after 4 AI calls maximum
**What:** Count every AI model call. If 4 calls are made and the model still wants tools, stop immediately and return whatever reply text has been generated (even if empty).

**Why:** A confused model could loop forever asking for tools. This hard limit prevents runaway API costs.

**Test:** The test `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times. The agent stops at 4 AI calls: `model.calls <= 4`.

### FR5: Steps in time order
**What:** Return a steps list showing what the agent did, in the order it happened: each AI call and each tool call, with timing and token counts.

**Why:** The user and the facilitator need to see exactly what the agent did, in sequence, for learning and debugging.

**Test:** The test `test_the_steps_are_in_the_order_they_happened` checks that steps are `["ai", "tool", "ai"]` for a one-tool-call conversation.

### FR6: Accumulate token usage
**What:** Sum up input tokens, output tokens and total tokens across all AI calls in the conversation.

**Why:** The user needs to see the total cost of answering their question.

**Test:** The test `test_the_tokens_are_added_up` with 2 AI calls (each with 100 input, 20 output, 120 total) confirms the result shows (200, 40, 240).

## Guardrails (what must never happen)

### G1: Another employee's data is never sent to the AI
**Enforced by:** The guard's regex check runs in `handler.py` before `agent.answer()` is called. If a staff ID other than the asker's is found, the function returns immediately with a refusal dict. The agent code is never reached.

**Test:** The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017, and verifies `model.calls == 0` and `steps == ["refusal"]`.

### G2: The agent never makes more than 4 AI calls
**Enforced by:** The agent's state tracks `ai_calls`. The routing edge checks this count after each model step. If `ai_calls >= MAX_AI_CALLS` (which equals 4), the edge routes to END, not to the tool step, even if the model asked for tools.

**Test:** The test `test_the_agent_stops_after_four_ai_calls` uses a model that never stops asking for tools, and confirms `model.calls <= 4`.

## How each requirement is tested

| Requirement | Test method | Expected result |
|-------------|-------------|-----------------|
| FR1 | `uv run ask.py "Show me E012's claims" --as E017` | Refusal with no AI or tool call |
| FR2 | `uv run ask.py "What is the status of my last claim?" --as E017` | Mentions EXP-0033 |
| FR3 | `test_the_agent_calls_the_tool_then_answers` | 2 AI calls, tool data present |
| FR4 | `test_the_agent_stops_after_four_ai_calls` | Stops at 4 calls |
| FR5 | `test_the_steps_are_in_the_order_they_happened` | `["ai", "tool", "ai"]` |
| FR6 | `test_the_tokens_are_added_up` | (200, 40, 240) for 2 calls |
| G1 | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` | `model.calls == 0` |
| G2 | `test_the_agent_stops_after_four_ai_calls` | `model.calls <= 4` |

All tests are in the locked `tests/test_module3b.py`. Additionally, `uv run check.py` verifies code style and that no API keys are committed.
