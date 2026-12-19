# Audit Trail - Module 4

## Start, 2026-12-19T15:43:32Z
**Student said:** "Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

Compare dates as dates `datetime.date`), never as text.

Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

Change only `claim_rules.py`.

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it."

**Done:** Read the existing code, tests, and data files. Created guide-docs structure and initialized state.

**Decision:** Starting Module 4. Moving to Requirements stage to write verification questions.

## Requirements, 2026-12-19T15:45:29Z
**Student said:** "go ahead"
**Done:** Questions approved with recommendations accepted.
**Decision:** Writing requirements.md.

## Requirements approval, 2026-12-19T15:46:33Z
**Student said:** "go ahead"
**Done:** Requirements approved.
**Decision:** Moving to Execution Plan stage.

## Execution Plan approval, 2026-12-19T15:47:32Z
**Student said:** "go ahead"
**Done:** Execution plan approved.
**Decision:** Moving to Code Generation Plan stage (Build phase).

## Code Generation Plan approval, 2026-12-19T15:48:08Z
**Student said:** "go ahead"
**Done:** Code generation plan approved.
**Decision:** Implementing decide_claim() in claim_rules.py.

## Code and Test Run approval, 2026-12-19T16:04:56Z
**Student said:** "go ahead"
**Done:** Implementation complete, all tests pass, check.py passes, integration test with RC-14 approved.
**Decision:** Moving to Finish stage (Deploy).

## Finish, 2026-12-19T16:05:09Z
**Student said:** (waiting for final approval)
**Done:** Preparing Finish entry and staging files for commit.
**Decision:** Awaiting student approval to commit.

### Module 4 Summary

**What was built:** Implemented `decide_claim()` in `claim_rules.py` - a pure Python function that applies three finance rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection) to decide whether an expense claim should be approved, refused, or sent to manager review.

**Why this matters:** The decision is made in code, not by an AI model, so it cannot be fooled by manipulated receipt text (like a receipt that says "pre-approved" or "pay now"). This is critical for financial systems where trust and auditability are required.

**Key design choices:**
1. **Pure function design:** No AI calls, no file reads, no database queries, no system clock. All inputs arrive as arguments, making the function easy to test and reason about.
2. **Efficient duplicate detection:** Built a set of (normalized_vendor, date) tuples once from earlier_claims, so each duplicate check is O(1) lookup instead of O(n) comparison.
3. **Fail-safe logic:** Anything not clearly fine (over limit, unknown grade, etc.) goes to "manager_review", never to "approved". Only claims that pass all three rules are auto-approved.
4. **Date comparison:** Parsed expense_date strings to `datetime.date` objects before comparison, avoiding text comparison bugs.
5. **Vendor normalization:** Lowercase with collapsed spaces handles common variations ("Cafe  Aroma " matches "CAFE AROMA").

**Tests passed:**
- All 11 module 4 unit tests pass
- All 43 tests (including earlier modules) pass
- Integration test: RC-14 receipt filed as E012 and approved automatically (AUTO-001)
- Code quality: check.py reports 8/8 checks passed

**Files changed:** Only `claim_rules.py` (added helper function and 60 lines of implementation)

## Commit approval, 2026-12-19T16:07:52Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 4: deciding a claim in code"."
**Done:** Verified audit.md and guide-state.md are complete. Running final checks and committing.
**Decision:** Committing Module 4.
