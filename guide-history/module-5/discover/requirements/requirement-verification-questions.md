# Module 5: Requirements Verification Questions

## Question 1: Token Expiry Boundary
When a token's expiry timestamp equals the current time (`now == expires_at`), should it be considered expired or still valid?

**Options:**
- A) Expired (token is valid only while `now < expires_at`)
- B) Still valid (token expires only when `now > expires_at`)
- C) Other (please describe)

**Recommended:** A - Expired at the boundary is safer and matches the test expectation.

[Answer]: A

---

## Question 2: Invalid Token Response
When `check_token()` returns "invalid", should it also extract and return the claim_id and decision from the malformed token, or return empty strings?

**Options:**
- A) Return empty strings for both claim_id and decision
- B) Try to extract and return them even if the signature is wrong
- C) Other (please describe)

**Recommended:** A - The docstring says "For 'invalid', return '' for claim_id and decision", and the test confirms this.

[Answer]:A

---

## Question 3: Claim ID Format Validation
The token pattern shows claim IDs like "EXP-0035". Should we validate that claim IDs strictly match this format (EXP- followed by digits)?

**Options:**
- A) Yes, enforce the EXP-NNNN pattern
- B) No, accept any claim_id as long as the token structure is correct
- C) Other (please describe)

**Recommended:** A - The test and docstring show this pattern, and strict validation prevents injection attacks.

[Answer]:A

---

## Question 4: Decision Value Validation
Should we validate that the decision is exactly "approve" or "reject", or accept any string in that position?

**Options:**
- A) Strictly validate: only "approve" or "reject" are valid
- B) Accept any string as the decision
- C) Other (please describe)

**Recommended:** A - The contract specifies only these two decisions, and validation prevents errors.

[Answer]:A

---

## Question 5: Signature Comparison Timing
The requirement says to use `hmac.compare_digest` to prevent timing attacks. Should we validate the signature AFTER checking format, or check format and signature together?

**Options:**
- A) Check format first, then signature (early return on bad format)
- B) Always compute and compare the signature even if format is bad
- C) Other (please describe)

**Recommended:** A - Checking format first is efficient and doesn't weaken security since format errors don't involve the key.

[Answer]:A

---

## Question 6: Database Transaction Isolation
Since `record_decision()` doesn't commit and relies on the caller's transaction, should we add any explicit locking or rely on SQLite's default behavior with the guarded UPDATE?

**Options:**
- A) Rely on the guarded UPDATE with the WHERE clause - SQLite handles concurrency
- B) Add explicit row locking (SELECT FOR UPDATE or similar)
- C) Other (please describe)

**Recommended:** A - The guarded UPDATE with the status check is atomic, and `approvals.py` uses `BEGIN IMMEDIATE` which prevents conflicts.

[Answer]:A

---

## Assumptions

1. **Character encoding:** The token payload is encoded as UTF-8 when computing the HMAC signature.

2. **Signature format:** The signature is always lowercase hexadecimal (64 characters).

3. **Expiry format:** The expiry is always a positive integer representing Unix timestamp (seconds since 1970).

4. **Thread safety:** We assume `approvals.py` handles transaction management correctly with `BEGIN IMMEDIATE` to prevent concurrent writes.

5. **Key security:** The secret key is at least 32 bytes (256 bits) for strong HMAC-SHA256 security, and is never logged or exposed.

6. **Status values:** The only transition we care about is from "manager_review" to either "approved" or "rejected", and `decided_by` is always set to "manager".
