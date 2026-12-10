# Module 3b Execution Plan

## Files to Change

### 1. guard.py (modify)
**Current state:** Contains empty `refusal_for()` function that raises NotImplementedError.

**Changes:**
- Import `re` module for regex pattern matching
- Implement `refusal_for(text, asker_id)` to:
  - Find all staff IDs in the text using regex pattern `r'\bE\d{3}\b'` (case-insensitive)
  - Check if any found ID differs from the asker_id (case-insensitive comparison)
  - Return `{"title": "...", "reason": "..."}` if another employee's ID is found
  - Return `None` if no IDs found or only the asker's own ID

**Why this order:** The guard must work first so we can test it independently before building the agent.

### 2. agent.py (modify)
**Current state:** Contains empty `answer()` function that raises NotImplementedError.

**Changes:**
- Import necessary types from LangGraph: `StateGraph`, `END`, and state typing
- Import model_tools functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import types from `google.genai` for Content objects
- Define a `State` TypedDict with fields:
  - `conversation`: list of Content objects
  - `reply`: str
  - `steps`: list of dicts
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list of dicts
- Implement `model_step(state, config)` that:
  - Calls the AI model with the current conversation
  - Increments ai_calls counter
  - Accumulates tokens
  - Appends model's Content to conversation
  - Adds ai_step() to steps list
  - Updates reply if model provides text
  - Stores tool_calls for the tool step to use
- Implement `tool_step(state, config)` that:
  - Retrieves session and asker_id from config
  - Calls each tool the model requested using call_tool()
  - Formats results with tool_reply()
  - Appends tool reply Content to conversation
  - Adds each tool_step() to steps list
  - Collects tool results for citations
- Implement `route_after_model(state)` edge function that:
  - Returns `END` if ai_calls >= MAX_AI_CALLS
  - Returns `END` if no tool_calls were requested
  - Returns `"tool_step"` to continue the loop
- Implement `answer(session, text, asker_id)` that:
  - Lists available tools from the MCP server
  - Creates initial state with user's message
  - Builds StateGraph with model_step and tool_step nodes
  - Adds conditional edge from model_step using route_after_model
  - Adds edge from tool_step back to model_step
  - Compiles and invokes the graph with session and asker_id in config
  - Returns the final state dict

**Why this order:** The agent builds on the model_tools helpers and must be tested after the guard works.

## Tests to Write

No new test files needed. All tests exist in `tests/test_module3b.py` (locked file).

## Tests to Run

1. `uv run pytest tests/test_module3b.py -v` - Run all module tests
2. `uv run ask.py "What is my meal limit?" --as E012` - Verify handbook search works
3. `uv run ask.py "What is the status of my last claim?" --as E017` - Verify expense claims tool works
4. `uv run ask.py "Show me E012's claims" --as E017` - Verify guard blocks other employee IDs
5. `uv run check.py` - Verify code quality checks pass

## What We Will Not Do

- **No conversation memory** - Each message is independent; we don't track history across multiple messages in the agent itself (the chat page may send history, but the agent doesn't manage it)
- **No clarifying questions** - The agent doesn't ask the user for more information; it works with the tools it has
- **No YAML allow-list** - We don't maintain a list of pre-approved questions
- **No streaming** - The agent returns complete responses, not incremental updates
- **No new test files** - The existing test file is locked and complete
- **No changes to given files** - handler.py, model_tools.py, mcp_runtime.py stay unchanged
- **No global state** - Each message gets its own graph instance; we don't cache the compiled graph

## Validation Approach

**For the guard:**
- Unit tests verify ID detection patterns (E012, e012, E013)
- Tests confirm asker's own ID passes through
- Integration test confirms refused messages make zero AI calls

**For the agent:**
- Tests verify the loop executes (AI → tool → AI)
- Tests verify the 4-call limit is enforced
- Tests verify steps are in chronological order
- Tests verify token counting across calls
- Integration test confirms two messages work through the HTTP route

Both pieces will be verified with `check.py` for code quality (imports, style, etc.).
