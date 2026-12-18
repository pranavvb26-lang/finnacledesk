# Module 2 Execution Plan

## Files to Change (in order)

### 1. `build_index.py` - `split_into_rules()` function
**What:** Implement the function that parses the cleaned handbook text into 12 rule passages.

**How:** Use `RULE_ID_PATTERN.finditer()` to find all rule headings (### **RULE-ID Title**). For each match:
- Extract `rule_id` from group 1 and `title` from group 2
- Extract `text` from the end of the heading to the start of the next rule heading (or end of file)
- Strip whitespace from the text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with these four fields

**Why first:** The index builder needs this before it can embed and store passages. The tests also use this directly.

### 2. `handbook_search.py` - `search()` function
**What:** Implement the function that finds the TOP_K (5) most similar passages to a question.

**How:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Parse Chroma's response: extract metadatas, distances, and documents
- For each result, build a dict with rule_id, title, text, source (from metadata) and score (1 - distance, clamped to [0,1])
- Return the list (Chroma already sorts by distance, so best match is first)

**Why second:** This depends on the index existing (built by step 1), and found_rule_ids depends on the passage format this returns.

### 3. `handbook_search.py` - `found_rule_ids()` function
**What:** Implement the function that filters rule IDs from Gemini's reply to only those the search found.

**How:**
- Extract the set of rule IDs that the search found: `{p["rule_id"] for p in passages}`
- Find all rule IDs in the reply using `RULE_ID.findall(reply)` (this uses the existing pattern)
- Keep only IDs that appear in the found set
- Deduplicate while preserving order: iterate through the reply's IDs and add each to the result list only if not already present
- Return the list

**Why last:** This is pure Python logic with no dependencies, but it's tested last in the test flow.

## Tests to Run (in order)

1. **`uv run pytest tests/test_module2.py`** - All module 2 tests (the live test will be skipped since we don't set RUN_LIVE=1)
2. **`uv run build_index.py`** - Build the full index with real Gemini embeddings, should end with "Rules indexed: 12"
3. **`uv run ask.py "What is my meal limit?" --as E012`** - Verify FIN-001 is cited
4. **`uv run ask.py "What does rule FIN-099 say?" --as E012`** - Verify no citation for FIN-099
5. **`uv run check.py`** - Code quality checks

## What We Will Not Do

- Change the embedding model (stays gemini-embedding-2)
- Change TOP_K or the search parameters
- Modify `handler.py`, `main.py`, or the UI
- Change the locked test file `tests/test_module2.py`
- Change the given helper functions (`open_collection`, `embed_question`, the download/cleaning logic)
- Add caching or optimization beyond the basic implementation
- Handle conversation history (Module 2 is single-turn only, as the tests show)
