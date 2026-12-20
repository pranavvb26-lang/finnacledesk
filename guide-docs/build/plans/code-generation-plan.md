# Code Generation Plan: Module 5

## Step 1: Import the required modules
- [x] Add `import hmac` and `import hashlib` at the top of `links.py`
- [x] Add `import re` for pattern matching claim IDs

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload as UTF-8
- [x] Compute HMAC-SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hexadecimal: `.hexdigest()`
- [x] Run the signature test to verify: `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex -v`

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`
- [x] Run the token creation test: `uv run pytest tests/test_module5.py::test_a_good_link_works -v`

## Step 4: Implement check_token() - structure validation
- [x] Remove the `raise NotImplementedError` line
- [x] Handle empty or whitespace-only tokens: return `("invalid", "", "")`
- [x] Split the token by dots: check for exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, signature from the parts
- [x] Validate claim_id matches the pattern `EXP-\d+` using regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is all digits (can be converted to int)
- [x] Validate signature is exactly 64 hexadecimal characters
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement check_token() - signature verification
- [x] Recompute the expected signature: call `sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare using `hmac.compare_digest(signature, expected_signature)`
- [x] If they don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() - expiry check
- [x] Convert expiry_str to int
- [x] If `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`
- [x] Run all check_token tests: `uv run pytest tests/test_module5.py -k "test_a" -v` and `uv run pytest tests/test_module5.py -k "test_an_expired" -v`

## Step 7: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor and check its `rowcount` attribute
- [x] Return `True` if rowcount is 1, `False` otherwise
- [x] Run the decision tests: `uv run pytest tests/test_module5.py -k "test_the" -v` and `uv run pytest tests/test_module5.py -k "test_a_second" -v` and `uv run pytest tests/test_module5.py -k "test_a_claim_that" -v`

## Step 8: Run all Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v` and confirm all tests pass

## Step 9: Run all tests (regression check)
- [x] Run `uv run pytest` and confirm all earlier modules' tests still pass

## Step 10: Integration test with approvals.py
- [x] Run `uv run approvals.py list` to check for waiting claims
- [x] If no claims are waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Copy an Approve link from the list output
- [x] Run `uv run approvals.py decide "<approve-link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"

## Step 11: Code quality check
- [x] Run `uv run check.py` and confirm all checks pass
