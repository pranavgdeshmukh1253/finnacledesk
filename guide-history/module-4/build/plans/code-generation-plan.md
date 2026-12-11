# Code Generation Plan: Module 4 - Claim Decision

## Steps

- [x] **Step 1:** Parse the expense_date string to a `datetime.date` object using `date.fromisoformat()`

- [x] **Step 2:** Build the duplicate detection set from `earlier_claims`:
  - Create a helper function or inline logic to normalize vendor names: `" ".join(vendor.lower().split())`
  - Build a set of `(normalized_vendor, expense_date)` tuples from earlier_claims
  - This ensures O(1) lookup for duplicate checking

- [x] **Step 3:** Check FIN-001 (meal limit):
  - Try to get `rules["meal_limit"].get(claim["grade"])`
  - If the grade exists in the limits and `claim["amount"] <= limit`, mark as passed
  - If the grade doesn't exist or amount exceeds limit, mark as failed
  - Create the check dict with rule_id="FIN-001", name, checked description, and passed boolean

- [x] **Step 4:** Check FIN-003 (deadline):
  - Calculate age in days: `(today - expense_date).days`
  - If age <= `rules["max_age_days"]`, mark as passed, else failed
  - Create the check dict with rule_id="FIN-003", name, checked description, and passed boolean

- [x] **Step 5:** Check FIN-008 (duplicate):
  - Normalize the claim's vendor the same way as earlier_claims
  - Check if `(normalized_vendor, expense_date)` is in the set
  - If in set, mark as failed (duplicate), else passed
  - Create the check dict with rule_id="FIN-008", name, checked description, and passed boolean

- [x] **Step 6:** Determine the decision and decided_by based on priority:
  - If FIN-008 failed: decision="refused", decided_by="FIN-008"
  - Else if FIN-003 failed: decision="refused", decided_by="FIN-003"
  - Else if FIN-001 failed or grade has no limit: decision="manager_review", decided_by=""
  - Else (all passed): decision="approved", decided_by="AUTO-001"

- [x] **Step 7:** Return the dict with keys: "decision", "decided_by", "checks" (list of three check dicts in order FIN-001, FIN-003, FIN-008)

- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass

- [x] **Step 9:** Run `uv run pytest` to ensure all tests including earlier modules pass

- [x] **Step 10:** Run `uv run check.py` to verify code quality (linting, type hints, style)

- [ ] **Step 11:** Test through the chat page: upload RC-14.png as E012, then file it, verify automatic approval

## Verification Criteria

After completing all steps:
- All unit tests in test_module4.py pass
- Full test suite passes
- Integration test shows "Approved automatically (AUTO-001)"
- Code quality check passes all lines
- No changes to any file except claim_rules.py
