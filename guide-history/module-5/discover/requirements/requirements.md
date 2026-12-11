# Module 5: Requirements

## Goal
Implement four security functions in `links.py` that protect manager approval links from forgery and ensure only the first decision is recorded, even when multiple clicks happen simultaneously.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign()` function creates a cryptographic signature using HMAC-SHA256:
- Takes a payload string and a secret key (bytes)
- Encodes the payload as UTF-8
- Returns the HMAC-SHA256 digest as 64 lowercase hexadecimal characters
- **Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the exact hex output, different keys produce different signatures, and all characters are valid hex.

### FR2: Token Assembly
The `make_token()` function builds a signed token with four dot-separated parts:
- Format: `claim_id.decision.expires_at.signature`
- Example: `EXP-0035.approve.1800172800.c4cc7040...`
- The signature covers only the first three parts (claim_id, decision, expiry)
- **Test:** `test_a_good_link_works()` verifies the token structure and that it passes validation.

### FR3: Token Validation
The `check_token()` function validates tokens against three failure modes:
- **Invalid:** Wrong format (claim_id not EXP-NNNN, decision not approve/reject, expiry not digits, signature not 64 hex chars) or signature mismatch
- **Expired:** Current time is at or after the expiry timestamp (`now >= expires_at`)
- **OK:** Properly formed and signed, not yet expired
- Returns `(outcome, claim_id, decision)` where outcome is "invalid", "expired", or "ok"
- For "invalid", returns empty strings for claim_id and decision
- **Test:** `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, `test_a_badly_formed_token_is_refused()`, and `test_an_expired_link_is_refused()` verify all rejection cases.

### FR4: Atomic Decision Recording
The `record_decision()` function records the manager's decision using a guarded UPDATE:
- Updates the claim's status and decided_by only if status is still 'manager_review'
- SQL: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Returns `True` if a row was updated (first click), `False` otherwise (already decided)
- Does not commit; the caller manages the transaction
- **Test:** `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, and `test_a_claim_that_is_not_waiting_is_never_changed()` verify the atomic behavior.

## Guardrails

### G1: Timing Attack Prevention
Signature comparison must use `hmac.compare_digest()`, never `==`. This prevents timing attacks where an attacker could learn parts of a valid signature by measuring how long comparisons take. A direct string comparison exits early when it finds the first mismatched character, revealing information through timing.
- **Enforcement:** Code review and the requirement in the rules.
- **Test:** Manual inspection of the `check_token()` implementation.

### G2: Race Condition Prevention
The "first click wins" rule must be enforced atomically. Two simultaneous clicks must not both record their decisions. Using a guarded UPDATE with `status = 'manager_review'` in the WHERE clause ensures only one click can change the status from 'manager_review' to 'approved' or 'rejected'. Reading the status first and then updating would create a race: both clicks could read 'manager_review' before either writes.
- **Enforcement:** Single UPDATE statement with status condition in WHERE clause; row count determines success.
- **Test:** `test_a_second_click_changes_nothing()` verifies that the second call returns False and makes no change.

### G3: Transaction Boundary Respect
`record_decision()` must not commit, because `approvals.py` manages the transaction and needs to update the `approval_requests` table in the same transaction. Committing inside `record_decision()` would break atomicity across both tables.
- **Enforcement:** No `conn.commit()` call in `record_decision()`.
- **Test:** Verify through integration testing with `approvals.py`.

### G4: Key Security
The secret signing key must never be printed, logged, or committed to version control. The key lives in `data/approval.key` which is already in `.gitignore`.
- **Enforcement:** Code never prints or logs the key; git pre-commit hook checks staged files.
- **Test:** `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing at Finish stage.

## Testing Strategy

**Unit tests** (`tests/test_module5.py`):
- Signature correctness and uniqueness
- Token assembly and structure
- All validation failure modes (changed characters, wrong key, bad format, expired)
- First-click-wins behavior with database

**Integration tests** (success criteria):
- `uv run approvals.py list` shows real approval links
- `uv run approvals.py decide "<link>"` records the decision once
- Second identical command reports "already recorded"

**Regression tests:**
- `uv run pytest` ensures earlier modules still pass
- `uv run check.py` verifies code quality

**Manual verification:**
- Only `links.py` modified
- No secrets in staged files
