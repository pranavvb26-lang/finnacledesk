# Requirements: Module 5 - Signed Links and First Click Wins

## Goal
Implement four functions in `links.py` that enable the manager to approve or reject expense claims through cryptographically signed links, ensuring links cannot be forged and that only the first decision is recorded even if the manager clicks multiple times.

## Functional Requirements

### FR1: Generate a cryptographic signature
**Function:** `sign(payload: str, key: bytes) -> str`

The signature is HMAC-SHA256 of the payload (encoded as UTF-8) using the secret key, returned as 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the output matches the expected HMAC-SHA256 hex digest, that different inputs produce different signatures, and that all characters are hexadecimal.

### FR2: Create a signed token
**Function:** `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`

Construct a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**Test:** `test_a_good_link_works()` verifies the token has the correct structure (four dot-separated parts starting with the claim_id and decision) and that `check_token()` accepts it as valid.

### FR3: Validate a token
**Function:** `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`

Returns `(outcome, claim_id, decision)` where outcome is:
- `"invalid"`: wrong format (not four parts; claim_id not matching EXP-\d+; decision not "approve" or "reject"; expiry not digits; signature not 64 hex chars) or signature mismatch
- `"expired"`: valid signature but current time (now) is at or after the expiry timestamp
- `"ok"`: valid and not expired

For "invalid", claim_id and decision are empty strings. The signature comparison uses `hmac.compare_digest()` to prevent timing attacks that could reveal the secret key.

**Test:** Multiple tests verify that good tokens pass (`test_a_good_link_works`), altered tokens fail (`test_a_changed_letter_is_refused`), wrong-key tokens fail (`test_a_link_signed_with_another_key_is_refused`), malformed tokens fail (`test_a_badly_formed_token_is_refused`), and expired tokens return "expired" with the claim_id and decision extracted (`test_an_expired_link_is_refused`).

### FR4: Record the decision atomically
**Function:** `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

Execute a single UPDATE statement that sets `status = new_status` and `decided_by = 'manager'` only WHERE `claim_id` matches AND `status = 'manager_review'`. Return `True` if the UPDATE changed a row (this click was first), `False` if it changed zero rows (someone already decided). Do not commit; the caller manages the transaction.

**Test:** `test_the_first_click_records_the_decision()` verifies the first call returns True and updates the database. `test_a_second_click_changes_nothing()` verifies a second call returns False and leaves the database unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` verifies that a claim with a different status is never modified.

## Guardrails

### G1: Links cannot be forged or altered
**How enforced:** Every token carries an HMAC-SHA256 signature computed over `claim_id.decision.expires_at` with a secret key (32 random bytes in `data/approval.key`, created once, never logged or committed). Changing any character in the token breaks the signature. The signature is compared using `hmac.compare_digest()`, not `==`, so the comparison time is constant regardless of how many characters match, preventing timing attacks that could reveal information about the key.

**Test:** `test_a_changed_letter_is_refused()` changes one character in various parts of a valid token (signature, decision, claim_id, expiry) and verifies each is rejected as "invalid". `test_a_link_signed_with_another_key_is_refused()` verifies that a token signed with a different key is rejected.

### G2: Only the first decision counts
**How enforced:** `record_decision()` uses a single guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The database returns how many rows changed: 1 means this click was first; 0 means the status was already something else. Two simultaneous clicks cannot both see `manager_review` and both write, because the WHERE clause acts as a lock: whichever transaction commits first changes the status, and the second transaction's WHERE clause finds zero matching rows.

**Test:** `test_a_second_click_changes_nothing()` calls `record_decision()` twice with different new_status values and verifies the first call returns True and updates the row, while the second returns False and changes nothing. The final status is the one from the first call.

### G3: The secret key never leaks
**How enforced:** The key lives in `data/approval.key` (already in `.gitignore`). The code never prints, logs, or commits it. Only the signature (the HMAC output) appears in tokens; an attacker cannot reverse HMAC-SHA256 to recover the key. The module's finish checklist includes a grep that rejects the commit if the key appears in any staged file.

**Test:** Manual verification at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` prints nothing (the pattern doesn't match the approval key format, but the check confirms no secrets are staged). `git check-ignore data/approval.key` confirms the key file is ignored.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module5.py` runs eleven tests covering signature generation, token creation, validation (good, altered, wrong-key, malformed, expired), and decision recording (first click, second click, wrong status).

2. **Integration test:** `uv run approvals.py list` shows a waiting claim with live Approve and Reject links. `uv run approvals.py decide "<link>"` exercises the full flow: token validation, database update, transaction commit, and returns "Decision recorded: approved". Running the same command again returns "Decision already recorded" (the guarded UPDATE found zero rows).

3. **Regression tests:** `uv run pytest` passes all earlier modules' tests, confirming that the new functions don't break existing behavior.

4. **Code quality:** `uv run check.py` runs the project's linter and style checks.
