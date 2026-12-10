# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (MODIFY)
Add the `get_my_expense_claims` tool after the `search_handbook` tool, following the same pattern.

**What will be added:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` (no fields)
- Helper function to read and parse `data/expense_claims.csv`
- The `@mcp.tool()` decorated function `get_my_expense_claims`
- Logic to extract `asker_id` from meta, filter claims, sort by `submitted_on` desc, return as JSON

**Lines:** Approximately 40-50 new lines after line 50 (after the search_handbook tool).

## Tests to Run

### Module-specific tests
1. **`uv run pytest tests/test_module3a.py`** - All 7 tests must pass:
   - Tool exists in MCP server
   - Employee sees only their own claims
   - Claims sorted newest first
   - All expected fields present
   - Tool takes no inputs
   - Missing asker is refused
   - Unknown employee gets empty list

2. **`uv run tools_check.py --as E017`** - Manual verification that E017 sees EXP-0033 only

3. **`uv run tools_check.py --as E012`** - Manual verification that E012 sees [EXP-0031, EXP-0027]

### System-wide validation
4. **`uv run check.py`** - All existing checks pass (env, endpoints, Gemini, LangSmith, handler, handbook index)

## What Will NOT Change

- **`tests/test_module3a.py`** - Locked test file, do not modify
- **`mcp_runtime.py`** - Already handles meta passing correctly
- **`handler.py`** - Agent logic comes in Module 3b, not this module
- **`data/expense_claims.csv`** - Given data file, use as-is
- **`data/employees.csv`** - Given data file, use as-is
- **`pyproject.toml`** - Dependencies already correct (`mcp==1.30.0`)
- **Any other Python files** - Single-file change to server.py only

## Implementation Order

1. Create empty input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
2. Write helper function `_read_expense_claims()` to load and parse the CSV
3. Write helper function `_filter_and_sort_claims(all_claims, employee_id)` for business logic
4. Implement the tool function with proper docstring and Context parameter
5. Add error handling for missing `asker_id`

## Verification Approach

**After implementation:**
1. Run pytest first to catch any immediate errors
2. Run tools_check.py with two different employees to verify filtering
3. Run check.py to ensure no existing functionality broke
4. Review that no print statements were added (only logger to stderr)

**Edge cases covered by tests:**
- Unknown employee ID (E999) → empty list
- No asker_id in meta → error
- Multiple claims for one employee → correct sorting
- Single claim → returned correctly
