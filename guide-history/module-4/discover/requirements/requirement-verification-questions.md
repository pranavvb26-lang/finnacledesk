# Requirement Verification Questions - Module 4

## Question 1: Check order and refusal priority
When a claim fails multiple rules (for example, both a duplicate and past the deadline), which rule's refusal reason should be reported?

A. The first rule that fails (FIN-001, then FIN-003, then FIN-008)  
B. FIN-008 duplicate wins, then FIN-003 deadline, then FIN-001 amount  
C. FIN-003 deadline wins, then FIN-008 duplicate, then FIN-001 amount  
D. Report all failures together  
E. Other (please describe)

**Recommended:** B. FIN-008 duplicate wins (the test `test_a_duplicate_wins_over_the_deadline` confirms duplicates are checked last and their refusal takes precedence).

**Why:** The test suite shows that when both duplicate and deadline fail, the decided_by is "FIN-008". This means we check in order but the last refusal wins.

[Answer]:B

---

## Question 2: Vendor normalization details
When comparing vendor names for duplicates, should we:

A. Normalize to lowercase and collapse all consecutive spaces to one space  
B. Normalize to uppercase and collapse all consecutive spaces to one space  
C. Remove all spaces entirely  
D. Other (please describe)

**Recommended:** A. Lowercase and collapse spaces (simpler, standard pattern).

**Why:** The test shows "CAFE AROMA" matching "Cafe  Aroma " (with extra spaces). Either lowercase or uppercase works; lowercase is more common in Python string normalization.

[Answer]:A

---

## Question 3: Edge case - grade lookup
If `claim["grade"]` is an empty string "", should the function:

A. Raise an exception  
B. Return manager_review (no known limit)  
C. Try to look it up from employees.csv  
D. Other (please describe)

**Recommended:** B. Return manager_review (the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this).

**Why:** The function is pure and receives the grade as an argument. An empty or unknown grade means no limit is found in the rules dict, so it goes to manager review.

[Answer]:B

---

## Question 4: Date comparison edge case
For the 30-day deadline, if the expense_date is a string in the claim dict, should we:

A. Parse it to datetime.date using datetime.strptime  
B. Parse it using date.fromisoformat  
C. Assume it arrives already as a date object  
D. Other (please describe)

**Recommended:** A. Parse with strptime for YYYY-MM-DD format (more explicit, handles validation).

**Why:** The docstring says expense_date is "YYYY-MM-DD" (a string), and the task requires comparing as date objects. The test fixture uses strings like "2026-12-07".

[Answer]:A

---

## Question 5: Checks structure
Each check dict must include "rule_id", "name", "checked", "passed". Should "checked" be:

A. A short description of what was compared (e.g., "₹2600 against limit of ₹2500")  
B. Just the values being compared (e.g., "2600, 2500")  
C. A boolean indicating whether the check was performed  
D. Other (please describe)

**Recommended:** A. A descriptive string showing what was compared (the test `test_each_check_says_what_was_compared` confirms "checked" is a truthy string).

**Why:** The test asserts `check["checked"]` is truthy and `isinstance(check["passed"], bool)`, suggesting "checked" is a string description, not a boolean. This helps humans understand what was tested.

[Answer]:A

---

## Assumptions

1. **Rules dict structure is fixed:** The rules dict always has the shape `{"meal_limit": {grade: amount}, "max_age_days": int}`. We don't need to handle missing keys.

2. **Earlier claims are well-formed:** Each dict in earlier_claims has "vendor" (string) and "expense_date" (string in YYYY-MM-DD format). No need for defensive checks.

3. **Amount is always numeric:** The claim["amount"] is a number (int or float), not a string requiring parsing.

4. **All three checks run every time:** Even when a claim will be refused, we return all three checks in the checks list, each with its passed status.

5. **Empty vendor is not a duplicate:** An empty string vendor does not match another empty string (edge case not in tests, but reasonable default).
