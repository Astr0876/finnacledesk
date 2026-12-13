# Execution Plan - Module 2: RAG over the Handbook

## Files to Change (in order)

### 1. `build_index.py` - Add `split_into_rules()`
Fill the `split_into_rules(text)` function to parse the cleaned handbook text and extract 12 rules. This function:
- Uses `RULE_ID_PATTERN.finditer()` to find all rule headings (e.g., "### **FIN-001 Meals**")
- For each match, extracts rule_id (group 1) and title (group 2)
- Extracts text from after the heading to the start of the next heading (or end of file)
- Strips leading/trailing whitespace from the text
- Returns a list of dicts with rule_id, title, text, and full_content

**Why first:** The index builder needs this to create the handbook index that the search functions will use.

### 2. `handbook_search.py` - Add `search()`
Fill the `search(question)` function to query the handbook index. This function:
- Calls `embed_question(question)` to get the question's embedding vector
- Calls `open_collection()` to get the Chroma collection
- Calls `collection.query(query_embeddings=[vector], n_results=TOP_K)` to find closest passages
- Builds a list of passage dicts, each with rule_id, title, text, source (from metadata) and score
- Calculates score as `max(0.0, min(1.0, 1.0 - distance))` where distance comes from Chroma
- Returns the passages (Chroma already sorts them best-first)

**Why second:** Once the index exists, we can search it. This enables handler.py to find relevant passages.

### 3. `handbook_search.py` - Add `found_rule_ids()`
Fill the `found_rule_ids(reply, passages)` function to filter rule IDs. This function:
- Uses `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Builds a set of passage IDs from the passages list for fast lookup
- Iterates through the found IDs, keeping only those in the passage set
- Uses a list to preserve first-mention order while deduplicating
- Returns the filtered list

**Why third:** This completes the RAG pipeline. Handler.py already calls this to filter citations.

## Tests to Write

No new test files needed. The locked tests in `tests/test_module2.py` cover all three functions:
- `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` test `split_into_rules()`
- `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` test `search()`
- `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` test `found_rule_ids()`

## What We Will Not Do

- **Not changing:** The download logic, embedding calls, or Chroma storage in `build_index.py`
- **Not changing:** `open_collection()` or `embed_question()` in `handbook_search.py`
- **Not changing:** `handler.py`, `main.py`, `ui/` folder, or the locked test file
- **Not adding:** New dependencies (chromadb 1.5.9 is already pinned)
- **Not adding:** Logging, error handling beyond what's already present, or config options
- **Not optimizing:** Batch embedding, caching, or index updates (out of scope for this module)

## Validation Steps

After implementing the three functions:
1. Run `uv run pytest tests/test_module2.py` to verify all tests pass
2. Run `uv run build_index.py` to build the index and confirm 12 rules indexed
3. Run `uv run ask.py "What is my meal limit?" --as E012` to test with a valid question
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` to test made-up rule filtering
5. Run `uv run check.py` to verify code formatting and linting
