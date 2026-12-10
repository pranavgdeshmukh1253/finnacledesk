# Module 3b Code Generation Plan

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of guard.py
- [x] Write regex pattern to match staff IDs: `r'\bE\d{3}\b'` with case-insensitive flag
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Convert asker_id to uppercase for consistent comparison
- [x] Check each found ID: if any differs from asker_id (case-insensitive), return refusal dict
- [x] Return `{"title": "Access Denied", "reason": "You can only view your own expense information."}` for other employee IDs
- [x] Return `None` if no other employee IDs found

## Step 2: Test the guard independently
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v`
- [x] Verify all three guard tests pass before moving to agent

## Step 3: Define agent state structure
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `Content` from `google.genai.types`
- [x] Import `ClientSession` from `mcp`
- [x] Import functions from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `State` TypedDict with fields:
  - `conversation`: list[Content]
  - `reply`: str
  - `steps`: list[dict]
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list[dict]
  - `tool_calls`: list (temporary storage for routing)

## Step 4: Implement model_step()
- [x] Define `async def model_step(state: State, config: dict) -> State`
- [x] Extract tools from config["configurable"]["tools"]
- [x] Call `await call_model(state["conversation"], tools)`
- [x] Increment `ai_calls` by 1
- [x] Add usage tokens to `input_tokens`, `output_tokens`, `total_tokens`
- [x] Append result["content"] to `conversation`
- [x] Append `ai_step(state["ai_calls"], result)` to `steps`
- [x] Update `reply` with result["text"] if not empty
- [x] Store result["tool_calls"] in state["tool_calls"] for routing
- [x] Return updated state

## Step 5: Implement tool_step()
- [x] Define `async def tool_step(state: State, config: dict) -> State`
- [x] Extract session and asker_id from config["configurable"]
- [x] Get tool_calls from state["tool_calls"]
- [x] For each tool call:
  - Call `await call_tool(session, call.name, call.args, asker_id)` with error handling
  - Measure time taken
  - Append `tool_step(call.name, result, seconds)` to steps
  - Append `{"name": call.name, "data": result}` to tool_results
  - Collect (call, result) tuple for tool_reply
- [x] Create tool reply Content using `tool_reply(calls_and_results)`
- [x] Append tool reply Content to conversation
- [x] Clear tool_calls list (no longer needed)
- [x] Return updated state

## Step 6: Implement route_after_model()
- [x] Define `def route_after_model(state: State) -> str`
- [x] Check if `ai_calls >= MAX_AI_CALLS`: return `END`
- [x] Check if `tool_calls` is empty or None: return `END`
- [x] Otherwise return `"tool_step"` to continue loop
- [x] This function only returns a string; it must not modify state

## Step 7: Implement answer() main function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Call `await list_tools(session)` to get available tools
- [x] Create initial user message: `Content(role="user", parts=[Part(text=text)])`
- [x] Initialize state dict with:
  - `conversation`: [user_message]
  - `reply`: ""
  - `steps`: []
  - `ai_calls`: 0
  - All token counts: 0
  - `tool_results`: []
  - `tool_calls`: []
- [x] Create StateGraph with State type
- [x] Add node "model_step" with model_step function
- [x] Add node "tool_step" with tool_step function
- [x] Set "model_step" as entry point
- [x] Add conditional edge from "model_step" using route_after_model
- [x] Add edge from "tool_step" to "model_step"
- [x] Compile the graph
- [x] Invoke with initial state and config containing tools, session, asker_id
- [x] Extract final state from result
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results

## Step 8: Test the agent
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls -v`
- [x] Verify all agent tests pass

## Step 9: Test through chat page route
- [x] Run `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page -v`
- [x] Verify the integration test passes

## Step 10: Run all tests together
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all 12 tests pass

## Step 11: Run manual success criteria tests
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify output cites FIN-001
- [ ] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [ ] Verify output mentions EXP-0033
- [ ] Run `uv run ask.py "Show me E012's claims" --as E017`
- [ ] Verify output is refused with no AI or tool steps

## Step 12: Run code quality checks
- [ ] Run `uv run check.py`
- [ ] Fix any issues reported
- [ ] Re-run until all checks pass
