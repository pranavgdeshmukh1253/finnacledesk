"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state that flows through the graph."""
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    tool_calls: list  # temporary storage for routing
    # Context needed by nodes
    tools: list[dict]
    session: ClientSession
    asker_id: str


async def model_step(state: State) -> State:
    """Call the AI model with the conversation and available tools."""
    tools = state["tools"]
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Update state
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add model's response to conversation
    state["conversation"].append(result["content"])
    
    # Add step showing this AI call
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Update reply if model provided text
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for routing decision
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step(state: State) -> State:
    """Call each tool the model requested and format results for the next model call."""
    session = state["session"]
    asker_id = state["asker_id"]
    tool_calls = state["tool_calls"]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
            seconds = round(time.time() - start, 2)
            
            # Add step showing this tool call
            state["steps"].append(make_tool_step(call.name, result, seconds))
            
            # Store result for citations
            state["tool_results"].append({"name": call.name, "data": result})
            
            calls_and_results.append((call, result))
        except Exception as e:
            seconds = round(time.time() - start, 2)
            
            # Add step showing the failed tool call
            state["steps"].append(make_tool_step(call.name, e, seconds))
            
            calls_and_results.append((call, e))
    
    # Create tool reply message for the model
    tool_reply_content = tool_reply(calls_and_results)
    state["conversation"].append(tool_reply_content)
    
    # Clear tool_calls now that we've processed them
    state["tool_calls"] = []
    
    return state


def route_after_model(state: State) -> str:
    """Decide where to go after a model call: tool step or end.
    
    This edge function ONLY returns the next node name. It must not modify state.
    """
    # Check if we've hit the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if model requested any tools
    if not state["tool_calls"]:
        return END
    
    # Continue to tool step
    return "tool_step"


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
    # Get available tools from MCP server
    tools = await list_tools(session)
    
    # Create initial user message
    user_message = types.Content(role="user", parts=[types.Part(text=text)])
    
    # Initialize state
    initial_state: State = {
        "conversation": [user_message],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
    }
    
    # Build the graph
    graph = StateGraph(State)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add conditional edge from model_step
    graph.add_conditional_edges("model_step", route_after_model)
    
    # Add edge from tool_step back to model_step
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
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
