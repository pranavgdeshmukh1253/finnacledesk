# Module 3b: Requirement Verification Questions

## Question 1: Staff ID pattern matching
When detecting staff IDs in the guard, should we match:
- A) Only exact patterns like E012 or e012 (letter E followed by exactly 3 digits)
- B) Any pattern that looks like a staff ID (E followed by 2-4 digits)
- C) Only validate against known employee IDs from employees.csv
- D) Other (please describe)

**Recommended:** A - The tests show E012, e012, E013, E017 patterns, all with exactly 3 digits.

**Reason:** The test cases use exactly 3 digits after E, and this is the simplest, most predictable pattern.

[Answer]: A

---

## Question 2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's and E013's claims"), should we:
- A) Refuse if ANY mentioned ID is not the asker's
- B) Allow if at least one ID is the asker's
- C) Only check the first staff ID found
- D) Other (please describe)

**Recommended:** A - Refuse if any ID belongs to another employee.

**Reason:** The guardrail is about privacy: showing another employee's data is never allowed, even if the asker's own ID is also mentioned.

[Answer]:A

---

## Question 3: LangGraph state structure
For the agent's state graph, what fields should the state TypedDict contain:
- A) Minimal: conversation (list of Content), reply (str), steps (list), counters (ai_calls, tokens), tool_results (list)
- B) Add: current_tool_calls (list) to track what the model just asked for
- C) Add: session and asker_id passed through state
- D) Other (please describe)

**Recommended:** A - Keep state minimal; session and asker_id can be passed as config to nodes.

**Reason:** LangGraph best practice is to keep state lean and use config for read-only context like session.

[Answer]: A

---

## Question 4: When to end the graph
The graph should end when:
- A) Model provides text (not empty) OR ai_calls reaches MAX_AI_CALLS (4)
- B) Model provides text (not empty) OR no more tool_calls OR ai_calls >= MAX_AI_CALLS
- C) Only when model provides final text; if MAX_AI_CALLS reached without text, return empty reply
- D) Other (please describe)

**Recommended:** B - Most complete: end on answer, no tools requested, or limit reached.

**Reason:** Handles all exit conditions: normal completion, model decides it's done (no tools), or safety limit.

[Answer]: B

---

## Question 5: Order of operations in routing edge
After a model call, the routing edge should:
- A) Check tool_calls first (if any, go to tool step), then check ai_calls limit, else END
- B) Check ai_calls limit first (if at limit, END), then check tool_calls
- C) Always check tool_calls and ai_calls together in one condition
- D) Other (please describe)

**Recommended:** B - Check limit first to enforce the guardrail strictly.

**Reason:** Even if the model asks for tools, if we've hit 4 calls, we must stop. The limit is a hard safety constraint.

[Answer]:B

---

## Question 6: Handling tool call failures
If a tool call raises an exception:
- A) Pass the error to the model in tool_reply() as the tool helpers already do, let model handle it
- B) Stop the agent immediately and return an error response
- C) Retry the tool call once before passing to model
- D) Other (please describe)

**Recommended:** A - Let the model see the error and decide what to do (like ask user to contact Finance team).

**Reason:** Model_tools.py already formats errors for tool_reply(); the model can explain the issue gracefully.

[Answer]:A

---

## Assumptions

1. **Staff ID format**: All staff IDs follow the pattern of letter 'E' (case insensitive) followed by exactly 3 digits (E012, e012).

2. **Guard runs synchronously**: The guard.refusal_for() function is synchronous (not async) as shown in handler.py's usage.

3. **Agent is async**: The agent.answer() function is async and receives a ClientSession that's already initialized.

4. **LangGraph compilation**: The StateGraph should be compiled once per message execution, not globally cached.

5. **State updates in nodes only**: Following LangGraph architecture, all state updates happen in node functions (model_step, tool_step), never in edge functions.

6. **Tool results structure**: Each tool result is stored as {"name": str, "data": Any} to match what handler.py expects for citations.

7. **Empty reply on limit**: If MAX_AI_CALLS is reached before the model provides text, reply stays empty string as tests show.

8. **No streaming**: The agent returns complete results, not streaming responses.
