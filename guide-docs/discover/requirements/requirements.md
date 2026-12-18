# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk must show verifiable sources so the finance team can check every answer.

## Functional Requirements

### R1: Split handbook into searchable passages

The handbook must be parsed into 12 individual rule passages, each starting with a heading like `### **FIN-001 Meals**`. Each passage contains:
- `rule_id`: the rule identifier (e.g., FIN-001)
- `title`: the rule name (e.g., Meals)
- `text`: the rule's content from after its heading until the next rule heading, with whitespace trimmed
- `full_content`: the complete text to embed, formatted as `"{rule_id} {title}\n\n{text}"`

A rule's text stops at the next rule header (###), not at section headers (##), so each rule captures exactly its own content without swallowing the next rule.

**Test:** Parse the handbook and verify 12 rules are found, each with all four fields, and FIN-001's text includes "2,500" but not "FIN-003".

### R2: Find closest passages by meaning

When a user asks a question, convert the question to a vector embedding and find the TOP_K (5) most similar handbook passages using cosine similarity. Each result includes the rule's metadata and a similarity score from 0 (completely different) to 1 (identical meaning).

The score is calculated as `1 - cosine_distance`, clamped to [0,1] to handle any floating-point edge cases. Results are returned best match first.

**Test:** Given a fake embedder that points at FIN-003, verify that FIN-003 is the first result with a score above 0.99, and all results are sorted by descending score.

### R3: Show only verified sources

When Gemini replies, extract all rule IDs it mentions (e.g., FIN-001, AUTO-001). Only show as citations the rule IDs that both (a) appear in Gemini's reply AND (b) were actually found by the search. Rule IDs Gemini invents (like FIN-099) that weren't in the search results never appear as citations.

Rule IDs are matched case-sensitively using the pattern `[A-Z]+-\d{3}`. Each rule appears at most once in the citation list, in the order Gemini first mentions it.

**Test:** If the search finds FIN-001 and FIN-003, but Gemini replies "FIN-001 and FIN-099", only FIN-001 is cited.

## Guardrails

### G1: No invented sources

The desk must never show a rule ID as a source unless the handbook search actually returned that rule. This prevents the finance team from wasting time checking references that don't exist or weren't used.

**Enforcement:** `found_rule_ids()` filters the reply's rule IDs against the passages list. Only IDs present in `passages` are returned.

**Test:** Ask "What does rule FIN-099 say?" and verify no citation appears for FIN-099 (since the handbook has no such rule).

### G2: Text extraction boundaries

Each rule's text must stop at the next rule heading (###), not continue into the next rule. This ensures the embeddings represent single, focused topics rather than merged rules.

**Enforcement:** `split_into_rules()` uses `RULE_ID_PATTERN.finditer()` to find all rule positions, then slices the text between consecutive matches.

**Test:** Verify FIN-001's text does not contain "FIN-003" (the next rule's ID).

### G3: Safe score calculation

Similarity scores must stay within [0,1] even if Chroma returns unexpected distance values due to numerical precision. This prevents negative scores or scores above 1 from breaking confidence calculations in the UI.

**Enforcement:** `search()` clamps the score using `max(0, min(1, 1 - distance))`.

**Test:** No specific test needed beyond R2; the clamping is defensive programming.

## How Each Requirement is Tested

- **R1, G2:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify parsing and boundaries.
- **R2:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify search ordering and score range.
- **R3, G1:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` verify filtering.
- **Success criterion 2:** `uv run build_index.py` confirms 12 rules indexed.
- **Success criterion 3:** `uv run ask.py "What is my meal limit?" --as E012` confirms FIN-001 is cited.
- **Success criterion 4:** `uv run ask.py "What does rule FIN-099 say?" --as E012` confirms no FIN-099 citation.
- **Success criterion 5:** `uv run check.py` confirms code quality.

## What This Module Does Not Include

- Changing the embedding model or search parameters (TOP_K stays 5)
- Modifying how handler.py uses the search results
- Adding user control over which passages are shown
- Implementing semantic chunking (we use the existing rule-per-passage approach)
