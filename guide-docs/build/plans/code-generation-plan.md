# Code generation plan: Module 3a

## Steps

### Step 1: Add the empty Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class below the existing models
- [x] It inherits from `BaseModel`
- [x] It has an empty body (just `pass`)
- [x] This enforces that the tool accepts zero parameters

### Step 2: Add the tool function skeleton
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] The function takes only `ctx`, no other parameters
- [x] Add the docstring describing what the tool returns

### Step 3: Write the docstring
- [x] State the tool returns expense claims for the requesting employee
- [x] List all 9 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- [x] State date format is YYYY-MM-DD and amounts are in rupees
- [x] State the tool takes no input
- [x] State claims are sorted newest first by submission date

### Step 4: Get and validate asker_id
- [x] Use `getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] If asker_id is None, raise `ValueError("Missing asker_id in request metadata")`
- [x] Log to stderr with `logger.info()` who called the tool

### Step 5: Read and parse the CSV file
- [x] Import `csv` module at the top
- [x] Open `data/expense_claims.csv` relative to the project root
- [x] Use `csv.DictReader` to parse the CSV with headers
- [x] Read all rows into a list

### Step 6: Filter claims for the asker
- [x] Filter the list to include only claims where `employee_id == asker_id`
- [x] If no claims match, the filtered list is empty (which is fine)

### Step 7: Sort claims newest first
- [x] Sort the filtered list by `submitted_on` field, descending
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

### Step 8: Return as JSON
- [x] Use `json.dumps()` to convert the list to JSON
- [x] Use `ensure_ascii=False` to handle Unicode characters (following search_handbook pattern)
- [x] Return the JSON string

## Technical details

**Why getattr() for meta:** The `ctx.request_context.meta` is an object (not a dict), so we use `getattr()` with a default of None. This safely handles missing asker_id.

**Why csv.DictReader:** This parses the CSV into dictionaries with column names as keys, so we can access `row["employee_id"]` directly. It's simpler than manually splitting lines.

**Why sorted() not sort():** The `sorted()` function returns a new sorted list, while `.sort()` modifies in place. Since we're filtering and sorting, `sorted()` is cleaner.

**Why ValueError:** Python uses ValueError for invalid arguments. The MCP library will catch this and return it as an error result with isError=True.

**Path handling:** The server runs from the project root (set in mcp_runtime.py's `cwd`), so `data/expense_claims.csv` is the correct relative path.
