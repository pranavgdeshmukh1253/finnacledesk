# Code Generation Plan: Module 3a

## Implementation Steps

### Step 1: Create the empty input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] Inherit from `BaseModel` with no fields defined
- [x] Add docstring: "The checked input of get_my_expense_claims. This tool takes no inputs."

### Step 2: Implement CSV reading helper
- [x] Add `_read_expense_claims()` function above the tool
- [x] Use `csv.DictReader` to read `data/expense_claims.csv`
- [x] Return list of dictionaries with all 8 fields
- [x] Handle file not found by returning empty list (graceful degradation)
- [x] Use Path from pathlib to construct file path relative to project root

### Step 3: Implement filtering and sorting helper
- [x] Add `_filter_and_sort_claims(all_claims, employee_id)` function
- [x] Filter: keep only claims where `claim["employee_id"] == employee_id`
- [x] Sort: by `claim["submitted_on"]` descending (newest first)
- [x] Return the filtered and sorted list

### Step 4: Implement the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function signature: `get_my_expense_claims(ctx: Context) -> str`
- [x] No input parameters besides `ctx` (enforces zero inputs)
- [x] Write comprehensive docstring for the AI model describing:
  - What it returns (employee's own expense claims)
  - That it takes no input
  - Each field name and format (expense_date as YYYY-MM-DD, amount in rupees)
  - That claims are sorted newest first

### Step 5: Add asker validation
- [x] At function start, call `asker_id = asker_id_from(ctx)`
- [x] Check `if asker_id is None:`
- [x] Raise `ValueError("No asker_id provided in request meta")` if None
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 6: Add business logic
- [x] Call `all_claims = _read_expense_claims()`
- [x] Call `my_claims = _filter_and_sort_claims(all_claims, asker_id)`
- [x] Return `json.dumps(my_claims, ensure_ascii=False)`

### Step 7: Verify no print statements
- [x] Review all added code to ensure no `print()` calls
- [x] Confirm only `logger.info()` or `logger.error()` for any output
- [x] Standard output must stay clean for MCP protocol

## Code Style Guidelines

- Follow the existing style in `server.py`
- Use type hints consistently (`str | None`, `list[dict]`)
- Keep helper functions before the tool function
- Match indentation (4 spaces)
- Use the existing imports (add `csv` and `Path` if needed)
- Keep functions focused and single-purpose

## Expected Code Size

- Empty input model: ~3 lines
- CSV reading helper: ~15 lines (with error handling)
- Filter and sort helper: ~8 lines
- Tool function with docstring: ~25 lines
- **Total: ~50 new lines**

## Testing Strategy After Implementation

1. Run `uv run pytest tests/test_module3a.py -v` to see all 7 tests
2. If any test fails, read the error message and fix before proceeding
3. Run `uv run tools_check.py --as E017` - should show 1 claim (EXP-0033)
4. Run `uv run tools_check.py --as E012` - should show 2 claims in correct order
5. Run `uv run check.py` - all 8 existing checks should still pass
