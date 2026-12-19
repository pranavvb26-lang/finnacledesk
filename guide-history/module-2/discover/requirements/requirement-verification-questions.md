# Module 2 Requirement Verification Questions

## Assumptions I'm making:

1. **Handbook structure is consistent:** Each rule starts with a heading matching `### **RULE-ID Title**` format, and the handbook file already downloaded has this structure.

2. **Chroma distance metric:** The collection uses cosine distance (as set in build_index.py), so the distance will be between 0 (identical) and 2 (opposite), which we convert to a 0-1 similarity score.

3. **Rule ID extraction:** The reply may mention rule IDs in natural text (like "FIN-001 says..." or "per FIN-001" or "see also FIN-001"), and we need to find all such mentions.

4. **Score range safety:** Chroma might return distances slightly outside [0,2] due to numerical precision, so we'll clamp the final score to [0,1].

5. **Search returns fewer than TOP_K:** If the handbook has fewer than TOP_K rules total, Chroma returns all of them (all 12 rules in this case).

6. **Empty question handling:** If a question is empty or the embedder fails, the search should handle it gracefully (though the given embed_question() function should handle this).

## Questions for clarification:

### Q1: When splitting rules, should the full_content include markdown formatting?
The handbook uses markdown headings (`###`) and other formatting. Should `full_content` preserve this, or should it be plain text?

**Options:**
- A. Keep markdown formatting in full_content _(Recommended)_
- B. Strip markdown formatting to plain text
- C. Keep the heading as plain text but preserve formatting in the body
- D. Other (please describe)

**Why I recommend A:** The embedder should see the same structure as a person reading the handbook, and markdown headings help identify structure. The given RULE_ID_PATTERN already strips the `**` from headings, so the ID and title are clean, but keeping formatting in the body is useful.

[Answer]: A

---

### Q2: When a rule's text runs until the next heading, what counts as "the next heading"?
The handbook has section headers like `## **Expense rules**` and rule headers like `### **FIN-001 Meals**`.

**Options:**
- A. Only rule headers (###) end a rule's text _(Recommended)_
- B. Any heading (## or ###) ends a rule's text
- C. Only headers matching RULE_ID_PATTERN end a rule's text
- D. Other (please describe)

**Why I recommend A:** Looking at the handbook structure, section headers (##) are organizational, while rule headers (###) are the actual rules. Each rule's text should run until the next rule starts.

[Answer]: A

---

### Q3: For the search score, should we handle negative distances or distances > 2?
Mathematically, cosine distance is in [0,2], but numerical precision could give outliers.

**Options:**
- A. Clamp to [0,1]: score = max(0, min(1, 1 - distance)) _(Recommended)_
- B. Trust Chroma completely: score = 1 - distance
- C. Raise an error if distance is outside [0,2]
- D. Other (please describe)

**Why I recommend A:** Defensive programming. If Chroma returns a distance of 2.0001 due to floating point, we get score = -0.0001, which could break confidence calculations. Clamping is safe.

[Answer]: A

---

### Q4: In found_rule_ids(), when the reply mentions a rule multiple times, should it appear once or multiple times in the result?
For example, if the reply says "FIN-001 covers meals. See FIN-001 for limits."

**Options:**
- A. Each rule ID appears once, in order of first mention _(Recommended)_
- B. Each rule ID appears every time it's mentioned, preserving duplicates
- C. Each rule ID appears once, in alphabetical order
- D. Other (please describe)

**Why I recommend A:** The result is used to filter citations, and we show each citation once. The "order of first mention" preserves the reply's emphasis: the rule mentioned first is probably most relevant.

[Answer]: A

---

### Q5: Should found_rule_ids() be case-sensitive when matching rule IDs?
Rule IDs in the handbook are uppercase (FIN-001), but the reply might use lowercase (fin-001).

**Options:**
- A. Case-sensitive: only exact uppercase matches _(Recommended)_
- B. Case-insensitive: match fin-001 or FIN-001
- C. Normalize both to uppercase before comparison
- D. Other (please describe)

**Why I recommend A:** The RULE_ID pattern is defined as `r"\b[A-Z]+-\d{3}\b"` (uppercase letters), and Gemini has been instructed to cite rule IDs in uppercase. If Gemini returns lowercase, it's not following instructions, and we shouldn't fix it silently.

[Answer]: A

---

### Q6: If the search finds no passages (empty index), should search() return an empty list or raise an error?
This shouldn't happen in production, but tests might use an empty collection.

**Options:**
- A. Return an empty list _(Recommended)_
- B. Raise a descriptive error
- C. Return a list with a single dummy passage explaining no results
- D. Other (please describe)

**Why I recommend A:** The handler already handles empty passage lists gracefully (falls back to the base system instruction). An empty list is a valid result meaning "no relevant rules found."

[Answer]: A

---

## Summary

Please fill in your answers above, then I'll write the requirements document. If any of my assumptions are wrong, please let me know!
