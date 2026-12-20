# Requirements - Module 4: decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review by applying three finance rules in plain Python code. The function is pure (no AI, files, database, or clock) so it can be tested reliably and cannot be fooled by manipulated receipt text.

## Functional Requirements

### FR1: Apply three rules in order
The function checks FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate), recording each check with what was compared and whether it passed.

### FR2: Decide based on rule outcomes
- **Approved (AUTO-001):** All three rules pass.
- **Refused (FIN-008):** A duplicate of an earlier claim (same vendor and date). Duplicate refusal takes precedence over deadline refusal.
- **Refused (FIN-003):** Expense date is more than 30 days old.
- **Manager review (no decided_by):** Claim amount exceeds the meal limit for the employee's grade, or the grade has no known limit, or any other condition that is not clearly fine.

### FR3: Normalize vendor names for duplicate detection
Build a set of (normalized_vendor, expense_date) pairs once from `earlier_claims`. Normalize vendors to lowercase with consecutive spaces collapsed to one space, so "CAFE AROMA" matches "Cafe  Aroma ". Each duplicate check is then a single set lookup.

### FR4: Compare dates as date objects
Parse the claim's `expense_date` string (YYYY-MM-DD format) to a `datetime.date` object before comparing with `today` for the deadline rule. Never compare dates as strings.

### FR5: Return structured decision
Return `{"decision": str, "decided_by": str, "checks": list}` where each check is `{"rule_id": str, "name": str, "checked": str, "passed": bool}`. The "checked" field describes what was compared (e.g., "₹2600 against limit of ₹2500 for grade 3").

## Guardrails

### GR1: Fail safe to manager review
Anything not clearly fine goes to "manager_review", never to "approved". This includes:
- Amount over the meal limit
- Grade not found in the meal_limit dict (empty string, unknown value)
- Any unexpected condition

**Enforcement:** Explicit checks for grade in `rules["meal_limit"]` and amount <= limit. Default decision is "manager_review" unless all three rules pass.

### GR2: Pure function - no external dependencies
No AI calls, no file reads, no database queries, no system clock inside `decide_claim()`. Everything needed arrives as arguments.

**Enforcement:** Function signature accepts all inputs (claim data, rules dict, earlier_claims list, today date). Code review and test suite verify no imports of db/file/network modules are used inside the function.

### GR3: Locked test suite must pass
The test file `tests/test_module4.py` defines the contract and cannot be changed. All 11 tests must pass.

**Enforcement:** Run `uv run pytest tests/test_module4.py` and verify all passed before marking complete.

## Testing

Each requirement is tested as follows:

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Three rules checked | `test_a_claim_that_passes_all_three_rules_is_approved` | Checks list has FIN-001, FIN-003, FIN-008 in that order |
| FR2: Approval when all pass | `test_a_claim_that_passes_all_three_rules_is_approved` | decision="approved", decided_by="AUTO-001" |
| FR2: Refusal for duplicate | `test_a_duplicate_is_refused_by_fin_008` | decision="refused", decided_by="FIN-008" |
| FR2: Refusal for late claim | `test_thirty_one_days_old_is_refused_by_fin_003` | decision="refused", decided_by="FIN-003" |
| FR2: Duplicate wins over deadline | `test_a_duplicate_wins_over_the_deadline` | decided_by="FIN-008" when both fail |
| FR2: Manager review for over limit | `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` | decision="manager_review", check[0].passed=False |
| FR2: Manager review for unknown grade | `test_no_known_limit_for_the_grade_goes_to_the_manager` | decision="manager_review" when grade="" |
| FR3: Vendor normalization | `test_a_duplicate_is_refused_by_fin_008` | "CAFE AROMA" matches "Cafe  Aroma " |
| FR3: Same vendor, different date OK | `test_same_vendor_on_another_day_is_not_a_duplicate` | decision="approved" |
| FR4: Date comparison | `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused` | 30 days passes, 31 fails |
| FR5: Check structure | `test_each_check_says_what_was_compared` | Each check has "checked" (string) and "passed" (bool) |
| GR1: Fail safe | `test_no_known_limit_for_the_grade_goes_to_the_manager` | Unknown grade → manager_review, not approved |
| GR3: All tests pass | `uv run pytest tests/test_module4.py` | "11 passed" in summary |

Additional integration test: File RC-14.png receipt as E012, confirm it, verify approved with AUTO-001.
