# Module 5 Audit Trail

## Start, 2026-12-20T10:04:41Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the given files (`links.py`, `approvals.py`, `approval_pages.py`, `tests/test_module5.py`), created guide-docs structure, started audit trail.
**Decision:** Moving to Requirements stage to ask questions about the implementation.

## Requirements, 2026-12-20T10:13:10Z
**Student said:** "go ahead"
**Done:** Received approval to proceed with recommended options (A for all six questions).
**Decision:** Writing requirements document with approved design choices.

## Requirements approval, 2026-12-20T10:14:10Z
**Student said:** "go ahead"
**Done:** Requirements document approved.
**Decision:** Moving to Execution Plan stage.

## Execution Plan approval, 2026-12-20T10:20:14Z
**Student said:** "go ahead"
**Done:** Execution plan approved.
**Decision:** Moving to Code Generation Plan stage.

## Code Generation Plan approval, 2026-12-20T10:22:48Z
**Student said:** "go ahead"
**Done:** Code generation plan approved.
**Decision:** Starting code implementation.


## Code and Test Run, 2026-12-20T11:11:28Z
**Student said:** "go ahead"
**Done:** Completed Steps 10-11: integration test with approvals.py and code quality check. Filed claim EXP-0035, tested approve link (first click recorded decision, second click changed nothing, reject link after approve also changed nothing). All 9 module tests pass, all 59 total tests pass, all 9 quality checks pass.
**Decision:** Student approved code and test results; proceeding to Finish stage.


## Finish, 2026-12-20T11:11:37Z
**Student said:** "go ahead"
**Done:** Module 5 complete. Implemented four cryptographic functions in links.py: sign() creates HMAC-SHA256 signatures, make_token() builds signed approval tokens, check_token() validates structure/signature/expiry using constant-time comparison, record_decision() uses a guarded UPDATE to enforce "first click wins". All 9 module tests pass, all 59 total tests pass, integration test confirms approval workflow works end-to-end, all 9 quality checks pass. The manager can now approve or reject claims through signed links that cannot be forged, and only the first click counts.
**Decision:** Ready to stage and commit changes.
