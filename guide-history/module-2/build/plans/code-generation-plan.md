# Module 2 Code Generation Plan

## Step 1: Implement `split_into_rules()` in build_index.py
- [x] Import `re` if needed (already imported)
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] Convert matches to a list to access them by index
- [x] For each match at index i:
  - [x] Extract `rule_id` from `match.group(1)` and `title` from `match.group(2)`
  - [x] Find text start position: `match.end()` (after the heading line)
  - [x] Find text end position: start of next match (matches[i+1].start()) or end of text for the last rule
  - [x] Extract text slice and strip whitespace
  - [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
  - [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

**Why this approach:** `finditer()` gives us both the matched groups (for rule_id and title) and the position (for slicing text boundaries). Processing matches in order ensures rules stay in handbook order.

## Step 2: Implement `search()` in handbook_search.py
- [x] Call `embedding = embed_question(question)` to get the question vector
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Call `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Check if results contain any passages (handle empty results)
- [x] Extract data from results: `ids`, `metadatas`, `distances` (Chroma returns lists of lists)
- [x] For each result at index i:
  - [x] Get metadata dict: `metadatas[0][i]`
  - [x] Get distance: `distances[0][i]`
  - [x] Calculate score: `max(0.0, min(1.0, 1.0 - distance))` (clamp to [0,1])
  - [x] Build passage dict with rule_id, title, text, source (from metadata) and score
  - [x] Append to passages list
- [x] Return passages list (already sorted by Chroma, best first)

**Why this approach:** Chroma's `query()` returns results in nested lists (batch format). We extract the first batch [0] since we query with one embedding. The clamping ensures safe scores even with floating-point oddities.

## Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Extract the set of rule IDs that the search found: `found_ids = {p["rule_id"] for p in passages}`
- [x] Find all rule IDs mentioned in the reply: `mentioned = RULE_ID.findall(reply)` (uses the existing pattern)
- [x] Create result list to track order
- [x] Iterate through mentioned IDs:
  - [x] If ID is in found_ids and not already in result list, append to result
- [x] Return result list

**Why this approach:** Using a set for found_ids makes lookup O(1). Iterating through mentioned IDs in order preserves the reply's ordering. Checking if ID is already in result deduplicates while maintaining first-mention order.

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all tests pass (live test skipped)
- [x] Check output for any failures or warnings

## Step 5: Build the index with real data
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Check for any errors during download, embedding, or storage

## Step 6: Test the complete flow
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify:
  - [x] Reply mentions FIN-001
  - [x] Citations section shows FIN-001
  - [x] No invented rule IDs appear in citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify:
  - [x] No citation appears for FIN-099 (since it doesn't exist)

## Step 7: Run code quality checks
- [x] Run `uv run check.py` and verify all checks pass
- [x] Fix any issues reported

## Notes

- Each step builds on the previous: split_into_rules enables building the index, search uses that index, found_rule_ids filters search results
- The test suite uses a fake embedder and throwaway collection, so no API key is needed for pytest
- The real index building (step 5) requires GEMINI_API_KEY in .env and will make ~12 API calls (one per rule)
- Chroma returns distances in the format `[[d1, d2, ...]]` (nested list), so we access with `[0][i]`
