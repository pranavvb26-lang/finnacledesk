# Code Generation Plan - Module 4: decide_claim()

## Implementation Steps

### Step 1: Parse the expense date
- [x] Import datetime at the top if not already present
- [x] Parse `claim["expense_date"]` string (YYYY-MM-DD format) to a `datetime.date` object using `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`

### Step 2: Build the duplicate detection set
- [x] Create a helper function `normalize_vendor(vendor: str) -> str` that converts to lowercase and collapses consecutive spaces to one space
- [x] Build a set of `(normalize_vendor(ec["vendor"]), ec["expense_date"])` tuples from `earlier_claims`

### Step 3: Check FIN-001 (meal limit by grade)
- [x] Look up `claim["grade"]` in `rules["meal_limit"]` dict
- [x] If grade not found, mark check as failed (amount will be treated as over limit)
- [x] If grade found, compare `claim["amount"]` <= limit
- [x] Create check dict with rule_id="FIN-001", name describing the rule, checked field showing what was compared, and passed bool

### Step 4: Check FIN-003 (30-day deadline)
- [x] Calculate claim age: `(today - expense_date).days`
- [x] Compare age <= `rules["max_age_days"]`
- [x] Create check dict with rule_id="FIN-003", name, checked field showing the dates/age compared, and passed bool

### Step 5: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor
- [x] Look up `(normalized_vendor, claim["expense_date"])` in the duplicate set
- [x] Create check dict with rule_id="FIN-008", name, checked field, and passed bool

### Step 6: Determine the decision
- [x] If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
- [x] Else if FIN-003 failed (deadline): decision="refused", decided_by="FIN-003"
- [x] Else if FIN-001 failed (over limit or no known limit): decision="manager_review", decided_by=""
- [x] Else all three passed: decision="approved", decided_by="AUTO-001"

### Step 7: Return the structured result
- [x] Return dict with keys: "decision", "decided_by", "checks" (list of the three check dicts in order FIN-001, FIN-003, FIN-008)

## Verification After Implementation
- [x] Run `uv run pytest tests/test_module4.py` - all 11 tests pass
- [x] Run `uv run pytest` - all earlier tests still pass
- [x] Run the integration test with RC-14.png
- [x] Run `uv run check.py` - all checks pass
