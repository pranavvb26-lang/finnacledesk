# Requirement Verification Questions: Module 5

## Question 1: Token validation order
When `check_token()` finds multiple problems with a token (for example, it's both malformed and expired), which outcome should it return?

**Options:**
- A. Return "invalid" for any structural problem first, only check expiry if the structure is good (recommended)
- B. Check expiry first, then structure
- C. Return whichever problem is found first
- D. Other (please describe)

**Why I recommend A:** The tests show that a badly formed token returns "invalid", and an expired but well-formed token returns "expired". This suggests we validate structure first, then check expiry only if the token is properly signed. It's also more efficient: why decrypt and verify something that's obviously wrong?

**[Answer]:**

---

## Question 2: Claim ID pattern
The docstring says "claim IDs look like EXP-0035". Should `check_token()` enforce this exact pattern?

**Options:**
- A. Yes, reject tokens where claim_id doesn't match the pattern EXP-\d+ (recommended)
- B. No, accept any non-empty claim_id
- C. Accept EXP- prefix but allow any suffix
- D. Other (please describe)

**Why I recommend A:** The tests use "EXP-0035" and "EXP-0036", and the docstring explicitly says "claim IDs look like EXP-0035". Being strict about the format is safer: if someone passes a malformed claim ID, we should reject it rather than trying to process it.

**[Answer]:**

---

## Question 3: Signature comparison timing
The requirement says to use `hmac.compare_digest()` to prevent timing attacks. Should I also use it for other comparisons in the token check?

**Options:**
- A. Use `hmac.compare_digest()` only for comparing the HMAC signatures
- B. Use it for all string comparisons in the validation (claim_id, decision, expiry)
- C. Use it for the signature and the decision field
- D. Other (please describe)

**Why I recommend A:** Timing attacks work by measuring how long a comparison takes to find mismatches. The secret we're protecting is the signing key, which only appears in the signature. The claim ID, decision, and expiry are all visible in the token, so there's no secret to leak from those comparisons. Using constant-time comparison everywhere would be slower without adding security.

**[Answer]:**

---

## Question 4: Empty or whitespace tokens
How should `check_token()` handle empty strings or whitespace-only input?

**Options:**
- A. Return ("invalid", "", "") immediately (recommended)
- B. Let the parsing fail naturally and return invalid
- C. Strip whitespace first, then check if empty
- D. Other (please describe)

**Why I recommend A:** The tests show that an empty string should return ("invalid", "", ""). Catching this early is clearer and avoids trying to split an empty string. The docstring shows the token is stripped in `approvals.py` before it reaches us, so we can assume leading/trailing space is already gone.

**[Answer]:**

---

## Question 5: Database transaction behavior
`record_decision()` doesn't commit, but should it do anything else with the transaction?

**Options:**
- A. Just execute the UPDATE and return; let the caller manage the transaction (recommended)
- B. Execute a ROLLBACK if the update changes zero rows
- C. Set a savepoint before the UPDATE
- D. Other (please describe)

**Why I recommend A:** The docstring is explicit: "Don't commit: approvals.py runs this inside its own transaction." Looking at `approvals.py`, the caller wraps everything in BEGIN/COMMIT/ROLLBACK, so we should just do the UPDATE and return the result. Any transaction control we add could conflict with what the caller is doing.

**[Answer]:**

---

## Question 6: Error handling in record_decision()
If the database UPDATE fails (for example, foreign key violation, database locked), should `record_decision()` catch the exception?

**Options:**
- A. Let any database exception propagate to the caller (recommended)
- B. Catch sqlite3.Error and return False
- C. Catch sqlite3.Error and log it, then re-raise
- D. Other (please describe)

**Why I recommend A:** Looking at `approvals.py`'s `decide()` function, it has a try/except that rolls back on any BaseException. That's the right place to handle errors: the caller knows the full context and can decide what to do. Our function should just do the UPDATE and report success or failure.

**[Answer]:**

---

## Assumptions

1. **The key is always 32 bytes:** The tests use `KEY = b"k" * 32`, and `approvals.py` creates the key with `secrets.token_bytes(32)`. I'll assume the key is always exactly 32 bytes, though HMAC-SHA256 works with any key length.

2. **Token format is strict:** Based on the docstring and tests, a valid token has exactly four parts separated by dots: `claim_id.decision.expiry.signature`. Anything else is invalid.

3. **Decision values:** Only "approve" and "reject" are valid decisions, as shown in the tests and in `approvals.py`'s DECISIONS dictionary.

4. **Expiry is seconds since Unix epoch:** The tests use timestamps like 1_800_000_000, and `approvals.py` calls `int(_now().timestamp())`. The expiry is a Unix timestamp in seconds (UTC).

5. **The connection in record_decision() is already open and ready:** We don't need to open it, configure it, or close it; just use it.
