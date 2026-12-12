# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should we include the rule's heading line in the `text` field, or only the content below the heading?

A. Include the heading line "### FIN-001 Meals" in the `text` field  
B. Only include the content below the heading in the `text` field (recommended)  
C. Put the heading in both `text` and as a separate `heading` field  
D. Other (please describe)

**Recommendation: B** - The docstring says `full_content = f"{rule_id} {title}\n\n{text}"`, which suggests the heading is reconstructed from components, so `text` holds only the body content.

[Answer]: B** - The docstring says `full_content = f"{rule_id} {title}\n\n{text}"`, which suggests the heading is reconstructed from components, so `text` holds only the body content.

---

## Question 2: Whitespace in rule text
Should we preserve all blank lines and indentation from the handbook, or normalize whitespace?

A. Keep all blank lines and indentation exactly as in the source  
B. Trim leading/trailing whitespace but keep internal blank lines (recommended)  
C. Collapse multiple blank lines to a single blank line  
D. Other (please describe)

**Recommendation: B** - The docstring says "with spaces trimmed", which suggests `.strip()` on the whole text, keeping the internal structure intact.

[Answer]: B** - The docstring says "with spaces trimmed", which suggests `.strip()` on the whole text, keeping the internal structure intact.

---

## Question 3: Score clamping
The score is "1 minus cosine distance, kept between 0 and 1". What if the calculation produces a value outside this range due to floating-point precision?

A. Trust that cosine distance is always 0 to 2, so 1-distance is always -1 to 1  
B. Clamp the result: `max(0.0, min(1.0, score))` (recommended)  
C. Raise an error if the score is outside 0 to 1  
D. Other (please describe)

**Recommendation: B** - "Kept between 0 and 1" suggests defensive clamping in case of edge cases or precision issues.

[Answer]: B** - "Kept between 0 and 1" suggests defensive clamping in case of edge cases or precision issues.

---

## Question 4: Rule ID extraction in found_rule_ids()
When searching for rule IDs in the reply, should we match case-insensitively (e.g., "fin-001" counts as "FIN-001")?

A. Exact case match only: "FIN-001" matches, "fin-001" does not (recommended)  
B. Case-insensitive: "fin-001" and "FIN-001" both match  
C. Try case-insensitive if exact match fails  
D. Other (please describe)

**Recommendation: A** - The RULE_ID pattern is `r"\b[A-Z]+-\d{3}\b"` (uppercase only), and the handbook uses uppercase consistently, so Gemini should return uppercase IDs.

[Answer]: A** - The RULE_ID pattern is `r"\b[A-Z]+-\d{3}\b"` (uppercase only), and the handbook uses uppercase consistently, so Gemini should return uppercase IDs.


---

## Question 5: Duplicate rule IDs in reply
If the reply mentions FIN-001 multiple times, should it appear once or multiple times in the returned list?

A. Return each ID once, in the order it first appears (recommended)  
B. Return each ID every time it appears  
C. Return each ID once, sorted by handbook order  
D. Other (please describe)

**Recommendation: A** - The docstring says "in the order the reply first names them", which implies deduplication and preserving first-mention order.

[Answer]: A** - The docstring says "in the order the reply first names them", which implies deduplication and preserving first-mention order.

---

## Question 6: Handling malformed headings
What should happen if a heading is malformed (e.g., missing the closing `**`, or wrong number of `###`)?

A. Skip that rule and log a warning  
B. Raise an error and stop processing  
C. Try to parse it anyway with a more lenient pattern  
D. Other (please describe)

**Recommendation: Trust the given RULE_ID_PATTERN** - The handbook is a controlled document, and the pattern is given. We should trust it matches all valid rules. If it doesn't match, that's not a rule.

[Answer]:The handbook is a controlled document, and the pattern is given. We should trust it matches all valid rules. If it doesn't match, that's not a rule.

---

## Assumptions

1. **The handbook ends cleanly**: The last rule's text runs to the end of the file, with no trailing content that isn't part of a rule.

2. **Chroma returns results sorted**: When we call `collection.query()`, the results come back sorted by distance (best match first), so we don't need to re-sort them.

3. **TOP_K is always available**: Even if the handbook has fewer than TOP_K rules, Chroma returns what it has without error.

4. **Passage metadata is complete**: Every passage returned by Chroma's query includes all required metadata fields (rule_id, title, text, source).

5. **Empty question handling**: If `embed_question()` or `search()` receives an empty string, it's the caller's responsibility to validate; we don't add special handling.

6. **Score precision**: We'll keep scores as Python floats and round only when displaying to users (the tests check `score > 0.99`, not `score == 1.0`).
