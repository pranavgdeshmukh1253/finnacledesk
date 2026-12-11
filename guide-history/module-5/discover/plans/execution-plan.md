# Module 5: Execution Plan

## Files to Change

### 1. `links.py` - Add four security functions
**Current state:** Four stub functions with docstrings, each raising `NotImplementedError`.

**Changes:**
- Import `hmac` and `hashlib` modules at the top
- Import `re` module for token pattern validation
- Implement `sign(payload: str, key: bytes) -> str`:
  - Create HMAC with SHA256 hash algorithm
  - Return hexadecimal digest (lowercase)
- Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`:
  - Construct payload: `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign()` to generate signature
  - Return `f"{payload}.{signature}"`
- Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`:
  - Validate format with regex: `EXP-\d+\.(approve|reject)\.\d{1,12}\.[0-9a-f]{64}`
  - Extract parts: claim_id, decision, expiry, provided_signature
  - Recompute expected signature using `sign()`
  - Compare signatures with `hmac.compare_digest()`
  - Check expiry: expired if `now >= expiry`
  - Return appropriate tuple based on validation result
- Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`:
  - Execute UPDATE with WHERE clause: `status = 'manager_review'`
  - Check `cursor.rowcount` to determine if row was updated
  - Return `True` if rowcount is 1, `False` otherwise

**Why this order:** The functions build on each other: `sign()` is used by `make_token()`, and both are needed for `check_token()`. `record_decision()` is independent but completes the security implementation.

## Tests to Write

No new test files needed. The locked test file `tests/test_module5.py` already covers all requirements:
- `test_the_signature_is_hmac_sha256_in_hex()` - signature generation
- `test_a_good_link_works()` - token assembly and validation
- `test_a_changed_letter_is_refused()` - tampering detection
- `test_a_link_signed_with_another_key_is_refused()` - key mismatch
- `test_a_badly_formed_token_is_refused()` - format validation
- `test_an_expired_link_is_refused()` - expiry checking
- `test_the_first_click_records_the_decision()` - atomic recording
- `test_a_second_click_changes_nothing()` - duplicate prevention
- `test_a_claim_that_is_not_waiting_is_never_changed()` - status guard

## What We Will Not Do

- **Not changing** `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- **Not adding** error logging or key management (already handled by `approvals.py`)
- **Not implementing** key rotation, link revocation, or rate limiting (out of scope)
- **Not adding** additional validation beyond the requirements (e.g., vendor signature, timestamp freshness beyond expiry)
- **Not creating** additional test files (existing tests are comprehensive)

## Integration Points

The four functions integrate with existing code:
- `approvals.make_token()` calls our `links.make_token()` with the loaded key
- `approvals.check_token()` calls our `links.check_token()` and adds expiry verification against stored value
- `approvals.decide()` calls our `links.record_decision()` within its transaction
- The secret key is loaded by `approvals._load_key()` and never exposed to our functions except as parameter

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module5.py` - all 9 tests must pass
2. Run `uv run pytest` - all earlier module tests must still pass
3. Run `uv run approvals.py list` - verify link generation works
4. Run `uv run approvals.py decide "<link>"` twice - verify first-click-wins behavior
5. Run `uv run check.py` - verify code quality
