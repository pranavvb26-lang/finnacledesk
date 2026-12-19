# Execution plan: Module 3a

## Files to change

**1. `finnacle_mcp_server/server.py`** (add the tool)
   - Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (empty class body)
   - Add the `@mcp.tool()` function `get_my_expense_claims` with:
     - Context parameter `ctx: Context` 
     - Docstring describing what it returns and that it takes no input
     - Logic to read asker_id from meta, error if None
     - Logic to read and parse `data/expense_claims.csv`
     - Filter claims where employee_id matches asker_id
     - Sort by submitted_on descending
     - Return as JSON string

## Tests to run

After writing the code:

1. **`uv run pytest tests/test_module3a.py`** — the locked test file
   - Checks the tool exists
   - Checks E017 sees only their claim
   - Checks E012's claims are sorted newest first
   - Checks claim fields match the description
   - Checks the tool has no inputs
   - Checks calls without asker fail
   - Checks unknown employee gets empty list

2. **`uv run tools_check.py --as E017`** — manual check
   - Should list only EXP-0033

3. **`uv run tools_check.py --as E012`** — manual check
   - Should list only E012's claims (EXP-0031, EXP-0027)

4. **`uv run check.py`** — project-wide checks
   - Should pass all lines

## What we will not do

- **Not changing** `mcp_runtime.py`, `handler.py`, or any other existing files
- **Not changing** the locked test file `tests/test_module3a.py`
- **Not adding** a database or caching layer (the tool reads the CSV each call)
- **Not validating** employee IDs against `data/employees.csv` (the tool accepts any ID)
- **Not building** the agent that decides when to call this tool (that's Module 3b)
- **Not testing** through the chat page yet (the agent integration comes later)

## Order of work

1. Read `data/expense_claims.csv` structure to understand the data format
2. Write the Pydantic input model (empty)
3. Write the tool function following the `search_handbook` pattern
4. Run all four test commands
5. Fix any failures
6. Verify against the checklist

This is one unit of work: add one tool to one file.
