# Requirements: Module 4 - Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to enforce three business rules (meal limit, deadline, duplicates) in plain Python code that cannot be fooled by prompt injection attempts on receipts.

## Functional Requirements

### FR1: Meal Limit Check (FIN-001)
The function checks if the claim amount is at or below the meal limit for the employee's grade. The limit is looked up in `rules["meal_limit"][grade]`. A claim exactly at the limit passes. A claim one rupee over goes to manager review. If the grade has no known limit, the claim goes to manager review (never to automatic approval).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Deadline Check (FIN-003)
The function checks if the expense is at most `rules["max_age_days"]` old (30 days). The age is calculated as `(today - expense_date).days`. An expense exactly 30 days old passes. An expense 31 days old is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, never as strings.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Duplicate Check (FIN-008)
The function refuses a claim if an earlier claim from the same employee has the same vendor and date. Vendors match when normalized (lowercase, all whitespace collapsed to single spaces, stripped). The function builds a set of normalized `(vendor, date)` pairs once from `earlier_claims`, so each lookup is O(1).

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decision Priority
The three rules are checked in order: FIN-001, FIN-003, FIN-008. All three checks are always recorded. The decision follows this priority:
- If FIN-008 fails (duplicate): refused with decided_by "FIN-008"
- Else if FIN-003 fails (past deadline): refused with decided_by "FIN-003"
- Else if FIN-001 fails or the grade has no limit: "manager_review" with decided_by ""
- Else (all pass): "approved" with decided_by "AUTO-001"

**Test:** `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved`

### FR5: Check Reporting
The function returns a dict with "decision", "decided_by", and "checks". The checks list has exactly three entries (FIN-001, FIN-003, FIN-008 in that order). Each check is a dict with "rule_id", "name", "checked" (a plain English description of what was compared), and "passed" (boolean).

**Test:** `test_each_check_says_what_was_compared`, `test_a_claim_that_passes_all_three_rules_is_approved`

## Guardrails

### G1: Pure Function - No I/O
`decide_claim()` must not call any AI, read files, query a database, or access the system clock. Everything it needs arrives as arguments. This makes it impossible for a prompt injection on a receipt to influence the decision logic, and makes the function easy to test.

**Enforcement:** The function signature accepts all needed data as arguments. Code review confirms no import of `os`, `open()`, `requests`, or Gemini client. The tests run without API keys.

### G2: Conservative Approval
Anything not clearly approvable goes to "manager_review", never to "approved". Examples: amount over the limit by even one rupee, a grade with no limit in the rules, a claim with missing data. Only claims that pass all three rules reach "approved".

**Enforcement:** The logic uses explicit checks with `<=` for the limit and returns "manager_review" for the else/KeyError cases. Code review confirms no optimistic assumptions.

### G3: Deterministic Duplicate Detection
Duplicate detection must be case-insensitive and whitespace-insensitive, but exact otherwise (no fuzzy matching, no partial matches). The normalization is: lowercase, strip leading/trailing space, collapse consecutive internal spaces to one space. A set built once from earlier_claims ensures O(1) lookup performance even with many claims.

**Enforcement:** Vendor normalization uses `" ".join(vendor.lower().split())`. The set is built before the loop. Tests confirm "CAFE AROMA" matches "Cafe  Aroma ".

## How Each Requirement Will Be Tested

- **Unit tests:** `tests/test_module4.py` has 11 locked tests covering each requirement. All must pass.
- **Integration test:** File RC-14.png as E012 through `ask.py`, confirm it approves automatically (AUTO-001).
- **Full suite:** `uv run pytest` must pass all tests from earlier modules.
- **Code quality:** `uv run check.py` must pass (linting, type hints, style).
