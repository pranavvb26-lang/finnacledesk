# Code generation plan: Module 3b

# Code generation plan: Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at top of guard.py
- [x] Define regex pattern `STAFF_ID = re.compile(r'\bE\d{3}\b', re.IGNORECASE)` to match staff IDs
- [x] In refusal_for(), find all staff IDs in text using pattern.findall()
- [x] Convert asker_id to uppercase for comparison
- [x] Check if any found ID (uppercased) differs from asker_id
- [x] If yes, return dict with title "Access denied" and reason explaining employees can only view their own data
- [x] If no other IDs found, return None
- [x] Remove the NotImplementedError

## Step 2: Import dependencies in agent.py
- [x] Import StateGraph and END from langgraph.graph
- [x] Import types from google.genai (already has import line)
- [x] Import ClientSession from mcp (already has import line)
- [x] Import the helper functions from model_tools: list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

## Step 3: Create the model_step function
- [x] Define async function model_step(state: dict) -> dict
- [x] Get conversation and tools from state
- [x] Call await call_model(conversation, tools)
- [x] Append the returned content to conversation
- [x] Increment ai_calls by 1
- [x] Add usage_metadata tokens to input_tokens, output_tokens, total_tokens
- [x] Create ai_step and append to steps list
- [x] If result has text, store it in state["reply"]
- [x] Store tool_calls in state for the routing edge to check
- [x] Return updated state

## Step 4: Create the tool_step function
- [x] Define async function tool_step(state: dict) -> dict
- [x] Get tool_calls from state (from last model response)
- [x] Get session and asker_id from state
- [x] For each tool call: call await call_tool(session, call.name, call.args, asker_id)
- [x] Catch exceptions and store as error results
- [x] Track time for each tool call
- [x] Collect (call, result) tuples
- [x] Create tool_reply message from tuples and append to conversation
- [x] For each tool call, append tool_step to steps list
- [x] Store successful tool results in tool_results list as {"name": name, "data": data}
- [x] Return updated state

## Step 5: Create the routing function
- [x] Define function should_continue(state: dict) -> str
- [x] Check if state has tool_calls and they are non-empty
- [x] Check if ai_calls < MAX_AI_CALLS
- [x] If both true, return "tools" (to route to tool_step)
- [x] Otherwise return "end" (to route to END)

## Step 6: Build the StateGraph in answer()
- [x] Create StateGraph() instance
- [x] Add node "model" with model_step function
- [x] Add node "tools" with tool_step function
- [x] Set "model" as the entry point
- [x] Add conditional edge from "model" using should_continue: "tools" -> "tools", "end" -> END
- [x] Add edge from "tools" back to "model"
- [x] Compile the graph

## Step 7: Initialize state and invoke the graph
- [x] Get tools list: await list_tools(session)
- [x] Create initial conversation: [types.Content(role="user", parts=[types.Part(text=text)])]
- [x] Create initial state dict with conversation, tools, session, asker_id, ai_calls=0, steps=[], tool_results=[], tokens at 0, reply=""
- [x] Invoke the compiled graph with initial state: final_state = await graph.ainvoke(initial_state)
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results from final_state
- [x] Remove the NotImplementedError

## Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module3b.py` and check all pass
- [x] Run the four ask.py commands from success criteria
- [x] Run `uv run check.py`
- [x] Fix any failures and re-run tests
