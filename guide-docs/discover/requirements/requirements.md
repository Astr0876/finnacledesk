# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only real sources: rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR-1: Split handbook into rules
`split_into_rules(text)` in `build_index.py` must parse the cleaned handbook text and return a list of rule dictionaries. Each rule starts with a heading that matches `RULE_ID_PATTERN` (e.g., "### **FIN-001 Meals**"). A rule's text runs from after its heading to the start of the next heading (or end of file), with leading and trailing whitespace trimmed. Each dict contains:
- `rule_id`: the uppercase ID (e.g., "FIN-001")
- `title`: the title text (e.g., "Meals")
- `text`: the rule's body content only, no heading
- `full_content`: formatted as `f"{rule_id} {title}\n\n{text}"`

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that the saved handbook yields exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has title "Meals", contains "2,500", and doesn't include "FIN-003" (proving it stops at the next heading).

### FR-2: Search for closest passages
`search(question)` in `handbook_search.py` must return the TOP_K (5) handbook passages closest to the question, ordered best match first. It calls `embed_question(question)` to get the question's vector, then `open_collection()` to get the Chroma index, then queries the collection. Each returned passage is a dict with `rule_id`, `title`, `text`, `source` (from metadata), plus `score`: the closeness from 0 to 1, calculated as `max(0.0, min(1.0, 1.0 - distance))` where distance is the cosine distance Chroma returns.

**Test:** `test_the_closest_rule_comes_first()` checks that with a fake embedder pointing at FIN-003, that rule comes first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms scores are descending, all between 0 and 1, and all required fields are present.

### FR-3: Filter out made-up rule IDs
`found_rule_ids(reply, passages)` in `handbook_search.py` must return only the rule IDs that (a) the reply mentions AND (b) the search actually found, in the order the reply first mentions them. It searches the reply for all matches of the RULE_ID pattern, deduplicates them preserving first-mention order, then keeps only IDs that appear in the passages list. This is plain Python string matching: no AI call.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` gives passages [FIN-001, FIN-003] and a reply mentioning FIN-099 and FIN-001, expecting [FIN-001] only. `test_a_made_up_rule_is_never_shown_as_a_source()` mocks the full flow: search returns FIN-001 and FIN-011, Gemini replies with FIN-001 and FIN-099, citations should list only FIN-001.

## Guardrails

### GR-1: Never show a made-up source
If Gemini's reply mentions a rule ID the search didn't find (e.g., FIN-099), that ID must never appear in the citations list shown to the user. Enforcement: `found_rule_ids()` filters the reply's IDs against the passages list before handler.py builds citations.

**Test:** Success criteria #4 asks FIN-099 and checks no citation appears. The test `test_a_made_up_rule_is_never_shown_as_a_source()` confirms this programmatically.

### GR-2: Keep API keys out of code and logs
No function should read, print, or search `.env`. To verify keys aren't in staged files, use: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` (shows file names only if keys found, nothing if clean).

**Test:** Manual check at Finish stage before commit.

### GR-3: Preserve the given structure
Don't change `RULE_ID_PATTERN`, the download logic, the embedding calls, or the locked tests. Keep `chromadb==1.5.9` as pinned in the project.

**Test:** `uv run check.py` will catch import or syntax errors. The pinned version is in pyproject.toml.

## How Requirements Will Be Tested

1. **Unit tests (locked):** `uv run pytest tests/test_module2.py` must pass all non-live tests with no modifications to that file.

2. **Index building:** `uv run build_index.py` must end with "Rules indexed: 12", confirming `split_into_rules()` found all 12 rules.

3. **Real query - valid ID:** `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001 (the meal rule) and show only rules the reply actually mentions.

4. **Real query - made-up ID:** `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099, because the search never finds it.

5. **Code quality:** `uv run check.py` (ruff format and lint) must pass every line.
