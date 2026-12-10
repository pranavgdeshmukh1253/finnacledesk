# Requirements: Module 3a - Employee Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims, ensuring no employee can access another's private financial data.

## Functional Requirements

### FR1: Tool returns only the asker's claims
The tool returns expense claims for the authenticated employee only, filtered by matching `employee_id` in the CSV to the `asker_id` from the request meta.

**Test:** `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033.

### FR2: Claims are sorted newest first
Claims are sorted by `submitted_on` date in descending order (most recent submission first).

**Test:** `test_claims_come_newest_first` - E012's claims return as [EXP-0031, EXP-0027].

### FR3: All claim fields are returned
Each claim includes all 8 CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**Test:** `test_each_claim_has_the_described_fields` - verifies all fields present and formats correct.

### FR4: Tool accepts no inputs
The tool's input schema has no properties, preventing the AI model from specifying an employee ID.

**Test:** `test_the_tool_takes_no_inputs` - schema has no properties.

### FR5: Unknown employees get empty list
When `asker_id` doesn't match any employee, return an empty list rather than raising an error.

**Test:** `test_an_unknown_employee_gets_no_claims` - E999 returns [].

## Guardrails (Security Requirements)

### GR1: Employee ID comes from system only
The `asker_id` MUST be read from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. It is NEVER an input parameter the AI model can set.

**How enforced:** Use an empty Pydantic input model and read from meta inside the tool function.

**Test:** `test_the_tool_takes_no_inputs` - no way for model to specify employee.

### GR2: Missing asker fails immediately
If `asker_id` is `None` (no authenticated user), raise a `ValueError` before reading any data.

**How enforced:** Check `asker_id is None` at function start and raise descriptive error.

**Test:** `test_a_call_with_no_asker_is_refused` - error message contains "asker".

### GR3: No data leaks via logging
All logging goes to standard error only. Standard output is reserved for MCP protocol messages.

**How enforced:** Use `logger.info()` which writes to stderr, never `print()`.

**Test:** Tool executes successfully through MCP runtime without protocol errors.

## Technical Constraints

- Read from `data/expense_claims.csv` using Python's `csv.DictReader`
- Return JSON array of dictionaries with string values exactly as in CSV
- Use `mcp` library version 1.30.0 (already pinned in `pyproject.toml`)
- Follow the pattern of existing `search_handbook` tool in `server.py`

## Success Criteria

1. All tests in `tests/test_module3a.py` pass
2. `tools_check.py --as E017` shows only EXP-0033
3. `tools_check.py --as E012` shows only E012's claims
4. `check.py` passes all validations
