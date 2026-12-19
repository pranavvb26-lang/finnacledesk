# Requirements verification questions - Module 3a

## Q1: What should happen when an employee has zero expense claims?
The test `test_an_unknown_employee_gets_no_claims` checks employee E999, who doesn't exist. Should the tool:

**A.** Return an empty list `[]` (the test expects this)  
**B.** Return an error saying "Employee not found"  
**C.** Return an error only if the asker_id is None, but return `[]` for any valid employee ID even if they have no claims  
**D.** Other (please describe)

**Recommended: A** — The test expects `[]`. An employee with no claims is a normal state (new employees, or just quiet months), so returning an empty list is cleaner than an error.

[Answer]:

---

## Q2: How should dates be sorted for "newest first"?
The claims CSV has `expense_date` (when the expense happened) and `submitted_on` (when the claim was filed). Which date defines "newest first"?

**A.** `expense_date` (when you paid the vendor)  
**B.** `submitted_on` (when you filed the claim)  
**C.** Either works; pick one  
**D.** Other (please describe)

**Recommended: B (submitted_on)** — From an employee's view, claims are sorted by when they filed them, not when they paid the bill. The test expects E012's claims as `["EXP-0031", "EXP-0027"]`, and looking at the data: EXP-0031 was submitted on 2026-12-02, EXP-0027 on 2026-11-21. If we sort by expense_date, the order would be EXP-0027 (2026-11-20) then EXP-0031 (2026-12-02), which is wrong.

[Answer]:

---

## Q3: What error message when asker_id is missing?
When `getattr(ctx.request_context.meta, "asker_id", None)` returns None, the tool must raise an error. What should it say?

**A.** "Missing asker_id in request metadata"  
**B.** "No asker provided"  
**C.** "Authentication required"  
**D.** Other (please describe)

**Recommended: A** — The test checks that the error contains "asker" (lowercase). "Missing asker_id in request metadata" is clear and technical, naming the exact field that's missing.

[Answer]:

---

## Q4: Should the tool validate that asker_id looks like an employee ID?
If asker_id is "E999" (doesn't exist in employees.csv) or "not-an-id", should the tool:

**A.** Accept it and return `[]` (no claims for this ID)  
**B.** Check employees.csv first, and error if the ID doesn't exist  
**C.** Check the format (starts with "E" and digits), error if malformed  
**D.** Other (please describe)

**Recommended: A** — The test `test_an_unknown_employee_gets_no_claims` expects `[]` for E999. Validating against employees.csv couples the tool to that file, and the desk may have employees who have no claims yet. The tool's job is "get claims for this asker_id"; if there are none, return `[]`.

[Answer]:

---

## Q5: Should all CSV fields be returned, or only some?
The claims CSV has these columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should the tool:

**A.** Return all 9 fields for each claim  
**B.** Return only the 8 fields the test checks (all except `decided_by`)  
**C.** Return a minimal subset (claim_id, amount, status, expense_date)  
**D.** Other (please describe)

**Recommended: A** — The test checks 8 fields exist, but doesn't forbid others. Returning everything gives the AI model full information. The tool's description will list what each field means, so the model knows what it's working with.

[Answer]:

---

## Assumptions

Based on my reading of the code and tests, I'm making these assumptions:

1. **CSV structure is stable**: The claims CSV has a header row, and the columns match what the test expects.

2. **No concurrency issues**: The tool will read the CSV each time it's called. This is fine for a learning project with a small dataset. A production system would use a database.

3. **Data quality**: The CSV has valid dates in YYYY-MM-DD format, and amounts are numeric. If the data is malformed, the tool will raise a Python error (which is acceptable for this module).

4. **Logger is already configured**: The module imports `logging` and creates a logger, following the pattern in `search_handbook`. Logging goes to stderr by default in Python.

5. **FastMCP conventions**: The tool will follow the same pattern as `search_handbook`: a Pydantic model for input validation (even though it has no fields), and return a JSON string.

Please review these questions and assumptions. I'll write the requirements once you've answered.
