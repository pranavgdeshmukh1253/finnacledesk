# Module 3b Requirements: The Guard and the Agent

## Goal

Add two guardrails to FinnacleDesk: a privacy guard that blocks questions about other employees' data before any AI call, and an agent loop that stops after 4 AI calls to prevent runaway costs. The guard examines incoming messages and refuses those asking about other employees' expense claims. The agent orchestrates the AI model's tool requests in a loop: model decides → desk calls tool → model answers, until the model provides a final answer or hits the 4-call limit.

## Functional Requirements

### FR1: Guard detects and refuses other employee IDs
The guard (`guard.refusal_for()`) examines the message text for staff IDs (pattern: E followed by 3 digits, case-insensitive, like E012 or e012). If any staff ID other than the asker's own ID appears, return a refusal dict with "title" and "reason" fields in plain language. If the message contains no staff IDs, or only the asker's own ID, return None to allow it through.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks "What is my last claim?" and "Show me E017's claims" from E017 pass through.

### FR2: Refused messages make no AI or tool calls
When the guard refuses a message, handler.py returns the refusal immediately. The AI model never sees the message and no MCP tools run.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the fake model's call counter stays at 0, and the response steps contain only a "refusal" kind step.

### FR3: Agent orchestrates model and tool calls in a loop
The agent (`agent.answer()`) builds a LangGraph StateGraph with:
- A model step that calls the AI with the conversation history and available tools
- A tool step that calls each requested MCP tool and formats results for the next model call
- A routing edge that decides: if the model asked for tools and fewer than 4 AI calls have been made, go to tool step; otherwise end

The conversation starts with the user's question. After each model call, if it requests tools, those tools run and their results go back to the model. This continues until the model provides a text answer or 4 AI calls have been made.

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies 2 AI calls happen (one asking for tools, one answering), the tool runs, and the reply text appears. `test_the_agent_stops_after_four_ai_calls` gives the model 100 tool turns but confirms it stops at exactly 4 AI calls.

### FR4: Steps returned in execution order
The agent returns a "steps" list showing what happened in chronological order: each AI call (using `ai_step()`) and each tool call (using `tool_step()`), so a typical flow shows ["ai", "tool", "ai"].

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the step kinds match ["ai", "tool", "ai"].

### FR5: Token usage tracked across all calls
The agent sums input_tokens, output_tokens and total_tokens from every AI call and returns them along with the ai_calls count.

**Test:** `test_the_tokens_are_added_up` verifies 2 AI calls with 100+20 tokens each result in totals of (200, 40, 240).

### FR6: Agent works through the chat page route
The agent must work when called through FastAPI's `/api/chat` route (via handler.py), which means each message gets its own MCP connection and event loop.

**Test:** `test_two_messages_in_a_row_through_the_chat_page` sends two messages via the HTTP client and verifies each gets its own connection and completes successfully.

## Guardrails (Enforced in Code)

### G1: Privacy - Other employees' data is never exposed
**What must never happen:** A user asks about another employee's expense claims (e.g., "Show me E012's claims" from employee E017) and receives data or an AI-generated response about that other employee.

**How code enforces it:** The guard runs in handler.py before any AI call or tool call. It uses a regex to find all staff IDs (E followed by 3 digits, case-insensitive) in the message text. If any found ID differs from the asker_id, the guard returns a refusal dict. Handler.py immediately returns this refusal without calling the agent, so the message never reaches the AI model or MCP tools.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` and manual test #4 (success criteria) verify that a refused message shows no AI or tool steps.

### G2: Cost control - Agent stops after 4 AI calls
**What must never happen:** A confused or looping AI model makes unlimited API calls for one message, running up costs.

**How code enforces it:** The agent maintains an ai_calls counter in its state. After each model call, the counter increments. The routing edge checks: if ai_calls >= MAX_AI_CALLS (which is 4), the graph ends immediately, even if the model requested more tools. This hard limit is checked in the edge logic (not the model's decision), so it cannot be bypassed by the AI.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives a fake model that requests tools 100 times and verifies it stops at exactly 4 AI calls.

## Non-Functional Requirements

### NFR1: Use existing helper functions
The agent calls the model only through `model_tools.call_model()`, tools only through `model_tools.call_tool()`, and uses `model_tools.tool_reply()`, `ai_step()`, and `tool_step()` for formatting.

### NFR2: State changes only in nodes
Following LangGraph design, state updates happen only inside node functions (model_step, tool_step), never in edge functions. Edge functions only return the name of the next node.

### NFR3: No changes to given files
Only `guard.py` and `agent.py` change. The files `handler.py`, `model_tools.py`, `mcp_runtime.py`, and `tests/test_module3b.py` remain unchanged.

## Out of Scope

The following are mentioned in the full FinnacleDesk build but are not part of this module:
- Conversation memory across multiple messages
- Asking clarifying questions back to the user
- A YAML allow-list of approved questions
- Streaming responses
