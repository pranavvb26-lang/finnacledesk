# Module 2 Interview Answers

## Questions Covered by Module 2
- **Q2**: How do you know the AI's answer is right? (partial)
- **Q6**: Which data structure or algorithm does your system rely on, and why?
- **Q7**: What does one answer cost, and how slow is it? (partial)
- **Q8**: What did you build, and how did you work? (partial)

---

## Q2: Answer Correctness (Module 2 contribution)

The system uses RAG (Retrieval-Augmented Generation) to ground AI responses in the company handbook. It retrieves the most relevant passages using **vector similarity search** and instructs Gemini to answer using those passages and cite their rule IDs.

The `found_rule_ids()` function validates the cited IDs against the rules actually retrieved, preventing made-up citations such as **FIN-099** from being accepted.

**Key validation:**
```python
# Check that cited rule IDs exist in retrieved passages
cited_rules = extract_rule_ids(response)
retrieved_rules = set(passage['id'] for passage in passages)
invalid_rules = cited_rules - retrieved_rules
if invalid_rules:
    # Log warning and remove made-up citations
```

**Example from testing:**
- When asked about FIN-099 (doesn't exist), the system retrieves no passages with that ID
- The validation removes FIN-099 from the response
- The final answer states "there is no such rule"

---

## Q6: Data Structures and Algorithms (Module 2)

### Vector Similarity Search (Handbook Search)
**What it is:** Vectors compared by similarity; the best k kept (top-k retrieval)

**Why it matters:** Finds meaning, not matching words. The employee can ask "meal limit" and get FIN-001 even though the handbook says "food expenses."

**Implementation:**
- Embeddings stored in ChromaDB
- Cosine similarity used to compare query vector with passage vectors
- Top 3-5 most similar passages retrieved

### Rule ID Validation (Set Membership)
**What it is:** A set of the IDs the search returned

**Why it matters:** Membership is checked in one step, however many rules there are. Using a set instead of a list makes the check O(1) instead of O(n).

**Implementation:**
```python
retrieved_rule_ids = set(passage['id'] for passage in passages)
if cited_rule not in retrieved_rule_ids:
    # Remove made-up citation
```

---

## Q7: Cost and Latency (Module 2 contribution)

Each handbook search query involves:
- **1 embedding call** to convert the question to a vector (~5-12 tokens)
- **1 generation call** to Gemini with the retrieved passages (~1,500-2,000 input tokens, ~50-200 output tokens)

**Example from testing:**
- Question: "What is my meal limit?"
- Embedding: 6 tokens
- Generation: 1,891 input tokens, 108 output tokens
- Total latency: ~16.87 seconds (includes embedding + generation)

---

## Q8: What I Built (Module 2)

I enhanced the RAG system with citation validation to prevent hallucinations.

**What was given:**
- Basic RAG implementation from Module 1
- Handbook with rule IDs (FIN-001, FIN-003, etc.)
- Test cases

**What I built:**
- Citation extraction logic to find rule IDs in responses
- `found_rule_ids()` validation function
- Logging for removed invalid citations
- Tests for hallucination prevention

**Git tag:** (Check git log for Module 2 completion tag)

**Key done check:**
- Asked about FIN-099 (made-up rule)
- System retrieved no passages with that ID
- Response said "there is no such rule" with no citation
- Proved the validation works

**Workflow:** Followed G.U.I.D.E. methodology with all documentation in `guide-history/module-2/`.
