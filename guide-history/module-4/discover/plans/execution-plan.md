# Execution Plan - Module 4: decide_claim()

## Files to Change

### claim_rules.py
**Change:** Implement the `decide_claim()` function body (currently raises NotImplementedError).

**What it will do:**
1. Parse the claim's expense_date string to a date object
2. Build a set of (normalized_vendor, date) pairs from earlier_claims for O(1) duplicate lookup
3. Check FIN-001: Look up meal limit for the grade, compare amount
4. Check FIN-003: Calculate age of claim in days, compare to max_age_days
5. Check FIN-008: Normalize the claim's vendor and check the duplicate set
6. Determine decision and decided_by based on which checks passed
7. Return the structured result dict

**Lines affected:** Body of `decide_claim()` function only (currently line 29, the raise statement). The docstring and signature stay unchanged.

## Tests to Run

### Unit tests (locked)
- `uv run pytest tests/test_module4.py` - all 11 tests must pass

### Integration tests
- Earlier modules: `uv run pytest` - verify no regressions
- End-to-end: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` - should return "Approved automatically (AUTO-001)"

### Code quality
- `uv run check.py` - all checks must pass (style, type hints, etc.)

## What We Will Not Do

- **Not changing** the locked test file `tests/test_module4.py`
- **Not changing** the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- **Not adding** any extra files (unless we want to add our own additional tests in a new file, but that's optional)
- **Not adding** external dependencies - only using Python stdlib (datetime module)
- **Not adding** AI calls, file I/O, database access, or system clock calls inside `decide_claim()`
- **Not adding** error handling for malformed inputs - the function assumes well-formed arguments as specified in the docstring

## Work Units

This is a single unit of work: implementing one pure function in one file. The implementation is straightforward - about 40-50 lines of Python to handle the three rules and structure the return value.
