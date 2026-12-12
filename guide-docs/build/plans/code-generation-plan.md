# Code Generation Plan - Module 2: RAG over the Handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings in the cleaned handbook text
- [x] For each match, extract rule_id from group(1) and title from group(2)
- [x] Store the starting position of each heading using match.start()
- [x] Create a list to hold the ending positions (next heading's start, or end of text for the last rule)
- [x] For each rule, slice the text from the end of its heading line to the start of the next heading
- [x] Strip leading and trailing whitespace from each rule's text using .strip()
- [x] Build the full_content string as f"{rule_id} {title}\n\n{text}"
- [x] Return a list of dicts, each with keys: rule_id, title, text, full_content
- [x] Verify it handles the last rule correctly (text runs to end of file)

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to find closest passages
- [x] Extract the results from the query response (ids, distances, metadatas are parallel lists)
- [x] For each result index i, build a passage dict with:
  - [x] rule_id from metadatas[0][i]["rule_id"]
  - [x] title from metadatas[0][i]["title"]
  - [x] text from metadatas[0][i]["text"]
  - [x] source from metadatas[0][i]["source"]
  - [x] score calculated as max(0.0, min(1.0, 1.0 - distances[0][i]))
- [x] Return the list of passage dicts (already sorted by Chroma, best match first)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply text
- [x] Build a set of passage_ids from [p["rule_id"] for p in passages] for fast lookup
- [x] Create an empty list called `found_ids` to hold the result
- [x] Create an empty set called `seen` to track IDs we've already added (for deduplication)
- [x] Iterate through the extracted rule IDs in order (preserving first-mention order)
- [x] For each rule_id, if it's in passage_ids and not in seen:
  - [x] Add it to found_ids
  - [x] Add it to seen
- [x] Return found_ids

## Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py` and confirm all non-live tests pass
- [x] Read the pytest output and verify the summary line shows all tests passed
- [x] Run `uv run build_index.py` and confirm it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 appears in citations
- [x] Run `uv run check.py` and confirm all checks pass

## Step 5: Document test results
- [x] Copy the actual pytest summary line output
- [x] Copy the final line from build_index.py showing "Rules indexed: 12"
- [x] Copy the citations section from the meal limit query showing FIN-001
- [x] Copy the check.py output showing all passes
- [x] Prepare these for the checklist verification at the Code and Test Run stage
