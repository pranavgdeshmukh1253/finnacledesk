# Module 5: Code Generation Plan

## Step 1: Add imports to links.py
- [x] Add `import hmac` at the top
- [x] Add `import hashlib` at the top  
- [x] Add `import re` at the top
- [x] Keep existing `import sqlite3`

**Why:** We need `hmac` and `hashlib` for signature generation, `re` for token format validation, and `sqlite3` is already imported for type hints.

---

## Step 2: Implement sign() function
- [x] Remove the `NotImplementedError` line
- [x] Create HMAC object: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexadecimal digest: `.hexdigest()`
- [x] Verify return value is lowercase (hexdigest returns lowercase by default)

**Why:** This is the foundation - both `make_token()` and `check_token()` need it. HMAC-SHA256 creates a 32-byte (256-bit) signature, and hexdigest converts it to 64 hex characters.

---

## Step 3: Implement make_token() function
- [x] Remove the `NotImplementedError` line
- [x] Build payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Generate signature: `signature = sign(payload, key)`
- [x] Return token: `return f"{payload}.{signature}"`

**Why:** This assembles the four-part token structure that `approvals.py` will embed in URLs. The signature covers only the first three parts to prevent tampering.

---

## Step 4: Implement check_token() function - Part A: Format validation
- [x] Remove the `NotImplementedError` line
- [x] Define regex pattern: `TOKEN_PATTERN = r"^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$"`
- [x] Match token against pattern: `match = re.match(TOKEN_PATTERN, token)`
- [x] If no match, return: `return ("invalid", "", "")`
- [x] Extract groups: `claim_id, decision, expiry_str, provided_sig = match.groups()`
- [x] Convert expiry to int: `expiry = int(expiry_str)`

**Why:** We validate format before computing the signature for efficiency. The regex ensures claim_id format (EXP-NNNN), valid decision (approve or reject), numeric expiry (up to 12 digits for large timestamps), and hex signature (exactly 64 chars).

---

## Step 5: Implement check_token() function - Part B: Signature verification
- [x] Recompute expected signature: `payload = f"{claim_id}.{decision}.{expiry}"`
- [x] Generate expected: `expected_sig = sign(payload, key)`
- [x] Compare using timing-safe function: `if not hmac.compare_digest(provided_sig, expected_sig):`
- [x] If mismatch, return: `return ("invalid", "", "")`

**Why:** We use `hmac.compare_digest()` instead of `==` to prevent timing attacks. This function always compares every character, taking the same amount of time regardless of where a mismatch occurs, so attackers can't learn about valid signatures through timing measurements.

---

## Step 6: Implement check_token() function - Part C: Expiry check
- [x] Check if expired: `if now >= expiry:`
- [x] If expired, return: `return ("expired", claim_id, decision)`
- [x] Otherwise return: `return ("ok", claim_id, decision)`

**Why:** Even with a valid signature, an expired link must be rejected. We return claim_id and decision for expired tokens (unlike invalid ones) so the caller can show a helpful message.

---

## Step 7: Implement record_decision() function
- [x] Remove the `NotImplementedError` line
- [x] Execute guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Check row count: `return cursor.rowcount == 1`

**Why:** The WHERE clause with `status = 'manager_review'` ensures atomic first-click-wins behavior. Only one UPDATE can change the status from 'manager_review', so the second click finds no matching rows and returns False. We don't commit because `approvals.py` manages the transaction.

---

## Step 8: Run tests
- [ ] Run module tests: `uv run pytest tests/test_module5.py -v`
- [ ] Verify all 9 tests pass
- [ ] Run all tests: `uv run pytest`
- [ ] Verify no regressions in earlier modules

**Why:** Tests confirm each function works correctly in isolation and that we haven't broken existing functionality.

---

## Step 9: Integration testing
- [ ] Run: `uv run approvals.py list`
- [ ] Verify a waiting claim shows with Approve and Reject links
- [ ] Copy one link and run: `uv run approvals.py decide "<link>"`
- [ ] Verify output: "Decision recorded: approved" (or rejected)
- [ ] Run the same command again
- [ ] Verify output: "Decision already recorded"

**Why:** This tests the full flow through `approvals.py` to ensure our functions integrate correctly with the transaction management and link generation.

---

## Step 10: Code quality check
- [ ] Run: `uv run check.py`
- [ ] Verify all checks pass

**Why:** Ensures code follows project standards and has no linting issues.
