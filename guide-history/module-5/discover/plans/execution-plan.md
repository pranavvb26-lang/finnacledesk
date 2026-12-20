# Execution Plan: Module 5

## Files to Change

### `links.py` (modify)
Fill in the four empty functions:

1. **`sign(payload: str, key: bytes) -> str`**
   - Import `hmac` and `hashlib`
   - Compute HMAC-SHA256 of payload (UTF-8 encoded) with the key
   - Return the digest as 64 lowercase hexadecimal characters

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Join claim_id, decision, and expires_at with dots
   - Call `sign()` on that string
   - Return the joined string with the signature appended

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Validate the token structure (four parts separated by dots)
   - Parse each part and validate its format (claim_id matches EXP-\d+, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars)
   - Recompute the signature and compare it with `hmac.compare_digest()`
   - If the signature doesn't match, return `("invalid", "", "")`
   - If the token is expired (now >= expiry), return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Check the cursor's rowcount: return True if it's 1 (this click was first), False if it's 0 (already decided)
   - Don't commit; the caller manages the transaction

## Tests to Write

No new test files. The existing `tests/test_module5.py` covers all four functions with eleven tests. I'll run them as I implement each function to confirm it works.

## What This Plan Will Not Do

- Not changing any of the given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding new features beyond the four required functions
- Not creating the secret key file (approvals.py creates it on first use)
- Not adding logging, error messages, or extra validation beyond what the requirements specify

## Order of Work

1. Implement `sign()` - the foundation for the other functions
2. Implement `make_token()` - builds on `sign()`
3. Implement `check_token()` - the most complex function, validates tokens
4. Implement `record_decision()` - the database operation
5. Run all tests and verify the integration with `approvals.py`
