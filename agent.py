"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


async def model_step(state: dict) -> dict:
    """Call the AI model and update state with its response."""
    conversation = state["conversation"]
    tools = state["tools"]
    
    result = await call_model(conversation, tools)
    
    # Append the model's content to conversation (Gemini needs it back unchanged)
    conversation.append(result["content"])
    
    # Update state
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store reply text if present
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool_calls for the routing edge to check
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tools_node(state: dict) -> dict:
    """Call the requested tools and update state with results."""
    tool_calls = state["tool_calls"]
    session = state["session"]
    asker_id = state["asker_id"]
    conversation = state["conversation"]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
            calls_and_results.append((call, result))
            
            # Store successful tool results
            state["tool_results"].append({"name": call.name, "data": result})
            state["steps"].append(make_tool_step(call.name, result, time.time() - start))
        except Exception as e:
            calls_and_results.append((call, e))
            state["steps"].append(make_tool_step(call.name, e, time.time() - start))
    
    # Create the tool reply message for Gemini
    conversation.append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: dict) -> str:
    """Route to tools if the model asked for them and we haven't hit the limit, else end."""
    has_tool_calls = state.get("tool_calls") and len(state["tool_calls"]) > 0
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    if has_tool_calls and under_limit:
        return "tools"
    return "end"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)
    
    # Initialize conversation
    conversation = [types.Content(role="user", parts=[types.Part(text=text)])]
    
    # Build the graph
    graph = StateGraph(dict)
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})
    graph.add_edge("tools", "model")
    
    compiled_graph = graph.compile()
    
    # Initialize state
    initial_state = {
        "conversation": conversation,
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "tool_calls": [],
    }
    
    # Run the graph
    final_state = await compiled_graph.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
