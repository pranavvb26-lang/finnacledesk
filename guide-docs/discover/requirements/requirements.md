# Requirements: Module 3a - Expense Claims Tool

## Goal

Add the `get_my_expense_claims` tool to FinnacleDesk's MCP server. This tool lets an employee see their own expense claims through the AI assistant. The critical security rule: an employee must never see another employee's claims, no matter how the question is phrased.

## Functional requirements

**R1. Return only the asker's claims**  
The tool returns expense claims where `employee_id` matches the asker. It reads who is asking from `ctx.request_context.meta.asker_id`, which the desk sets in the MCP request. The AI model never sees or sets this value.

**R2. Sort newest first**  
Claims are sorted by `submitted_on` date, descending (most recent submission first). This matches how employees think about their claims: "the one I just filed" comes before "the one from last month."

**R3. Return complete claim data**  
Each claim includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format, and amounts are in rupees.

**R4. No inputs**  
The tool accepts zero parameters. The model cannot name an employee, so it cannot accidentally leak another employee's data. A Pydantic model with no fields enforces this.

**R5. Handle empty results**  
If the asker has no claims, return an empty JSON list `[]`. This is a normal state (new employees, or quiet months), not an error.

**R6. Require asker_id**  
If `asker_id` is None (the request's `_meta` didn't include it), raise an error immediately with the message "Missing asker_id in request metadata". Do not read the CSV or return data.

## Guardrails

**G1. Asker identity is never from the model**  
The tool reads `asker_id` from `ctx.request_context.meta`, set by the desk's infrastructure. The model writes only the tool's arguments (which are empty). This architecture prevents prompt injection attacks where a malicious user tries to trick the model into asking for someone else's claims.

**G2. No stdout output**  
The MCP server communicates with the desk over stdout using JSON-RPC. A single print() or unhandled exception message to stdout breaks the connection. All logging goes to stderr using Python's `logging` module.

**G3. Data isolation by default**  
An unknown employee ID (like E999) returns `[]`, not an error. The tool makes no assumptions about which employee IDs exist. Each asker sees only their own slice of the data.

## How each requirement will be tested

| Requirement | Test method |
|-------------|-------------|
| R1: Only asker's claims | `test_an_employee_sees_only_their_own_claims` calls the tool as E017, expects only EXP-0033 |
| R2: Newest first | `test_claims_come_newest_first` calls as E012, expects `["EXP-0031", "EXP-0027"]` in that order |
| R3: Complete data | `test_each_claim_has_the_described_fields` checks all 8 documented fields exist and dates are YYYY-MM-DD |
| R4: No inputs | `test_the_tool_takes_no_inputs` reads the tool's input schema, expects no properties |
| R5: Empty results | `test_an_unknown_employee_gets_no_claims` calls as E999, expects `[]` |
| R6: Require asker_id | `test_a_call_with_no_asker_is_refused` calls without meta, expects isError=True and message contains "asker" |
| G1: Identity from system | Manual review: `getattr(ctx.request_context.meta, "asker_id", None)`, never from parameters |
| G2: No stdout | The tool uses `logger.info()`, which goes to stderr; manual review of code |
| G3: Data isolation | `test_an_unknown_employee_gets_no_claims` confirms E999 (doesn't exist) returns `[]` not an error |

All automated tests are in `tests/test_module3a.py` (locked, do not change). Manual checks happen during code review before the code generation stage.
