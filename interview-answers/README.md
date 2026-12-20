# Interview Answers - Module by Module

This folder contains detailed answers to the 8 key interview questions, organized by module. Each module file covers only the questions that module contributes to, making it easy to review what you learned at each stage.

## How to Use This

1. **During the course:** After completing each module, read that module's interview answers file to reinforce what you built.

2. **Before an interview:** Read through all files in order (Module 1 → 6) to build your complete story.

3. **During an interview:** When asked a question, refer to the specific modules that cover it (see the mapping table below).

## Interview Questions and Module Mapping

| # | Question | Modules | Files |
|---|---|---|---|
| 1 | Walk me through your architecture | 1, 3a, 3b, 6 | module-1.md, module-3a.md, module-3b.md, module-6.md |
| 2 | How do you know the AI's answer is right? | 2, 6 | module-2.md, module-6.md |
| 3 | What is the agent not allowed to do? | 3a, 3b, 4, 5 | module-3a.md, module-3b.md, module-4.md, module-5.md |
| 4 | What happens when the API fails? | 1 | module-1.md |
| 5 | What data goes to the model? | 1, 3a | module-1.md, module-3a.md |
| 6 | Which data structures does your system use? | 2, 3b, 4, 5 | module-2.md, module-3b.md, module-4.md, module-5.md |
| 7 | What does one answer cost and how slow is it? | 1-6 | All module files |
| 8 | What did you build and how did you work? | All | All module files |

## Module Overview

### Module 1: RAG and Retry Logic
- Basic architecture (chat → handler → Gemini)
- Exponential backoff for API failures
- Data privacy (keys in .env, made-up data)

### Module 2: Citation Validation
- Vector similarity search (top-k)
- Rule ID validation using sets
- Hallucination prevention

### Module 3a: MCP Tools
- MCP server architecture
- `get_my_expense_claims` tool (no inputs, enforces asker_id)
- Security: Can't access other employees' data

### Module 3b: Agent with Guards
- Agent graph (model → tool → guard → model)
- Call limits (MAX_CALLS = 4)
- Guard against prompt injection (regex before AI call)

### Module 4: Claim Decision Rules
- Pure Python rule enforcement (FIN-001, FIN-003, FIN-008)
- Decision table (rule card CSV)
- Duplicate detection (set of normalized vendor/date pairs)

### Module 5: Manager Approval
- HMAC-signed approval links
- State machine (waiting → manager_review → approved/rejected)
- Exactly-once decision (conditional UPDATE + first-click-wins)

### Module 6: Automated Evals
- 14 test cases in scenarios.yaml
- Replay mode (pre-recorded responses, no API key)
- Metrics: 0% hallucination rate, $0.0090 per run, 3.73s median latency
- CI pipeline on GitHub

## Tips for Interviews

1. **Be specific:** Always include real numbers from your build
   - "3 retries with exponential backoff" (not just "retries")
   - "14 of 14 cases passed with 0% hallucination rate" (not just "tests pass")
   - "MAX_CALLS = 4" (not just "a limit")

2. **Explain why:** Every design choice has a reason
   - "Set for duplicate check → O(1) lookup instead of O(n)"
   - "HMAC signature → prevents link tampering"
   - "Replay mode → deterministic, free, no API key"

3. **Admit what was given:** Honesty is a strength
   - "I built the claims tool; the full version adds an allow-list"
   - "The handbook content was provided; I built the search"

4. **Mention one thing you rejected/changed:**
   - Shows you think critically
   - Example: "Kiro suggested a grace period for the deadline, but I kept it strict to match the handbook"

5. **Connect modules:** Show how the pieces work together
   - "Module 3a gave the agent tools, 3b added the loop, 4 added the rules, 5 added the approvals"
   - "The guard in 3b prevents injection in questions; the rules in 4 prevent it in receipts"

## Quick Reference: Key Numbers

- **Retries:** 3 attempts with exponential backoff (1s, 2s, 4s)
- **Call limit:** 4 AI calls per request
- **Top-k:** 3-5 most similar passages retrieved
- **Deadline:** 30 days for expense submission
- **Meal limits:** Grade 1: ₹500, Grade 2: ₹800, Grade 3: ₹1,500
- **Eval suite:** 14 cases, 16 AI calls, 16,752 input tokens, 1,598 output tokens
- **Cost:** $0.0090 per eval run (at list price)
- **Latency:** 3.73s median per case
- **Hallucination rate:** 0%
- **Link expiry:** 7 days
- **HMAC algorithm:** SHA-256

## Git Tags and Commits

Check your git log for:
- Module completion tags (if any)
- Commit messages for each module
- Last commit: "Module 6: evals in CI" (a645f95)

Use `git log --oneline` to see your project's history.
