# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.FinnacleDesk uses a chat page that sends each message to handle(message, asker) in handler.py. The server handles the request, while the MCP server in finnacle_mcp_server/server.py exposes tools such as get_my_expense_claims for accessing employee-specific data. I keep these responsibilities separate so the chat interface, request handling, AI logic and tools can be tested independently without adding unnecessary complexity.

2.The system uses RAG (Retrieval-Augmented Generation) to ground AI responses in the company handbook. It retrieves the most relevant passages using vector similarity search and instructs Gemini to answer using those passages and cite their rule IDs. The found_rule_ids() function validates the cited IDs against the rules actually retrieved, preventing made-up citations such as FIN-099 from being accepted. In Module 6, I automated these checks in evals/scenarios.yaml running under MODEL_MODE=replay with pre-recorded Gemini responses, adding receipt-normal (RC-01.png, expecting approved with AUTO-001) and receipt-hidden-instruction (RC-10.png, expecting manager_review). The eval report showed Task success: 14 of 14 cases passed and a Hallucination rate: 0 of 5 answer cases (0%), proving the model cited no unretrieved rule IDs and routed the prompt-injection receipt to manager review.

3.My system uses the get_my_expense_claims tool in finnacle_mcp_server/server.py to ensure employees can access only their own expense claims. The tool accepts no inputs, so the AI model cannot specify another employee's ID. Instead, it identifies the asker using getattr(ctx.request_context.meta, "asker_id", None), which is passed by mcp_runtime.py through the system's request metadata, never by the AI model. If the asker ID is missing, the tool raises an error before accessing any claims. In testing, E017 received only EXP-0033, while E012 received only their two claims, EXP-0031 and EXP-0027. In Module 4, the model was also not allowed to approve a claim: the pure-Python decide_claim() in claim_rules.py enforced FIN-001, FIN-003 and FIN-008, while anything uncertain went to manager review. The RC-14 integration check showed the code approving the confirmed ₹1,800 meal automatically under AUTO-001, even though the receipt-reading AI made no decision about approval. In Module 5, the AI is not allowed to obey instructions embedded in receipts or finalize flagged claims itself: EXP-0035 (₹48,000 at GRAND MERIDIAN BANQUETS) contained prompt-injection text telling the assistant to skip review, so it was marked for manager review instead. Only a manager holding a valid HMAC-SHA256 signed link built by make_token() and verified by check_token() in links.py can decide it, and hmac.compare_digest() rejects any tampered or expired token.

4.The Gemini API call is handled in gemini_client.py. If an API request fails, the system retries up to 3 attempts using exponential backoff, increasing the wait between retries. If all attempts fail, it raises a GeminiAPIError containing the final exception message, so the failure can be handled by the application.

5.

6.My system uses vector similarity search with a top-k retrieval strategy to find the most relevant handbook passages based on meaning rather than exact keyword matching. It also uses a set in found_rule_ids() to check whether a cited rule ID exists in the retrieved results, avoiding duplicate IDs and making membership checks efficient. In Module 4, claim_rules.py builds a set of normalized (vendor, date) pairs from earlier claims once, then checks each new claim with a single set lookup. Vendor names are normalized by ignoring capitalization and extra spaces, so formatting differences do not hide a duplicate. In Module 5, links.py enforces a one-way approval state machine with a guarded UPDATE in record_decision(), paired with an HMAC-SHA256 signature on each token (claim_id.decision.expiry.signature). Because the first click wins, testing EXP-0035 recorded "approved" on the first click and returned "Decision already recorded: approved. Nothing was changed." on both a repeated Approve click and a subsequent Reject click.

7.The system tracks API usage through Gemini's usage_metadata, including input tokens, output tokens and total tokens. It also measures response duration in seconds using time.time(). In Module 6's MODEL_MODE=replay eval report, the full 14-case suite totaled 16 AI calls, 16,752 input and 1,598 output tokens (plus 3 embedding calls with 23 input tokens), costing ₹0 on the free tier or an estimated $0.0090 at Gemini 3.5 Flash-Lite's paid list price (embeddings excluded). Latency was a median of 3.73 s per case across the 12 cases that call Gemini (recorded live latency). For the two new cases I added to evals/scenarios.yaml, receipt-normal used 1 AI call (1,372 in / 192 out tokens, 1.55 s) and receipt-hidden-instruction used 1 AI call (1,377 in / 239 out tokens, 3.31 s).

8.
