# Execution Plan: Module 4 - Claim Decision in Code

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules. This is the only application code change for this module.

**Changes:**
- Parse `expense_date` string to `datetime.date` for the deadline check
- Build a set of normalized `(vendor, date)` tuples from `earlier_claims` for O(1) duplicate lookup
- Check FIN-001: amount <= meal_limit for grade (handle missing grade gracefully)
- Check FIN-003: (today - expense_date).days <= max_age_days
- Check FIN-008: (normalized_vendor, expense_date) not in earlier_claims_set
- Build the checks list with rule_id, name, checked description, and passed boolean for each rule
- Return decision ("approved", "refused", or "manager_review"), decided_by, and checks

## Tests to Write

No new test files. The locked tests in `tests/test_module4.py` are sufficient and must pass.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module4.py` - all 11 tests must pass
2. **Full test suite:** `uv run pytest` - all tests including earlier modules must pass
3. **Integration test:** 
   - `uv run ask.py --receipt receipts/RC-14.png --as E012` (upload receipt)
   - `uv run ask.py "Yes, file it" --as E012` (confirm filing)
   - Expected result: "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` - all checks must pass

## What We Will Not Do

- **No changes to given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py` remain unchanged
- **No new test files:** The locked tests are sufficient (though we could add extra tests in a new file, the module doesn't require it)
- **No database or API changes:** This module is pure Python logic
- **No UI changes:** The chat page already works; we're just filling in the decision logic
- **No configuration changes:** Rule limits are read from `data/rule_card.csv` by `claim_decision.py` (already working)
- **No defensive validation:** We trust that `claim_decision.py` provides valid inputs (non-empty strings, valid date format, numeric amount)

## Implementation Strategy

The function will:
1. Parse the expense_date string to a date object
2. Build the duplicate detection set once (normalize vendors: lowercase, collapsed spaces)
3. Run all three checks and record the results
4. Decide based on priority: duplicate > deadline > over-limit/no-limit → manager_review
5. Return the structured result

This keeps `decide_claim()` pure (no I/O), testable, and impossible to fool with prompt injection.
