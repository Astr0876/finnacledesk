# Requirement Verification Questions: Module 3a

## Question 1: Error handling for missing asker_id
When a call arrives with no `asker_id` in the request's `_meta`, what error should the tool raise?

A. `ValueError` with message "asker_id is required"  
B. `RuntimeError` with message "No asker identified"  
C. `ValueError` with message "No asker identified" *(Recommended: matches the test's check for "asker" in the error message)*  
D. Other (please describe)

**Why recommended:** The test checks for "asker" in the error message (lowercase). A ValueError is the standard Python exception for missing required values.

[Answer]: C

---

## Question 2: CSV reading approach
How should the tool read `data/expense_claims.csv`?

A. Use Python's built-in `csv` module with DictReader  
B. Use `pandas.read_csv()` *(Recommended: simpler, handles data types well, and pandas might already be a dependency)*  
C. Read as plain text and parse manually  
D. Other (please describe)

**Why recommended:** Pandas simplifies CSV reading and sorting. If pandas is already in the dependency tree (through chromadb or other libraries), it adds no new dependencies.

[Answer]: B

---

## Question 3: Date format in returned JSON
The CSV has dates like "2026-12-07". Should the tool return them exactly as-is, or parse and reformat them?

A. Return exactly as-is from the CSV (strings like "2026-12-07") *(Recommended: simple, already matches YYYY-MM-DD format)*  
B. Parse to date objects and convert back to YYYY-MM-DD strings  
C. Return as ISO 8601 timestamps with time  
D. Other (please describe)

**Why recommended:** The CSV already has dates in YYYY-MM-DD format. No transformation needed.

[Answer]: A

---

## Question 4: Amount data type
The CSV has amounts like "650" and "4200". Should they be returned as numbers or strings?

A. Return as integers (650, 4200) *(Recommended: proper data type for calculations)*  
B. Return as floats (650.0, 4200.0)  
C. Return as strings from the CSV ("650", "4200")  
D. Other (please describe)

**Why recommended:** Amounts are whole rupees in the CSV. Integers are cleaner than floats for whole numbers and easier for the AI model to work with.

[Answer]: A

---

## Question 5: Sorting mechanism
Claims must come "newest first" by expense_date. If two claims have the same date, what's the tiebreaker?

A. No tiebreaker needed; same-date order doesn't matter *(Recommended: the requirement is "newest first", not a full sort specification)*  
B. Use submitted_on as secondary sort  
C. Use claim_id as secondary sort  
D. Other (please describe)

**Why recommended:** The tests check only that claims are ordered by expense_date descending. Within one date, order doesn't affect correctness.

[Answer]: A

---

## Question 6: Logging level for the tool call
Should the tool log every call, like `search_handbook` does?

A. Yes, log at INFO level with asker_id: `logger.info("get_my_expense_claims called by %s", asker_id)` *(Recommended: consistency with search_handbook, helps debug access patterns)*  
B. Yes, but log at DEBUG level  
C. No logging needed for this tool  
D. Other (please describe)

**Why recommended:** Matches the existing pattern in `search_handbook` and provides an audit trail of who accessed their claims.

[Answer]: A

---

## Assumptions

1. **The CSV structure is stable:** All claims in `data/expense_claims.csv` have the eight fields shown in the test: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`. If a field is missing, the tool will fail.

2. **Empty string is acceptable for optional fields:** The CSV has empty values for `decided_by` in pending claims. These will be returned as empty strings in the JSON.

3. **Employee IDs are case-sensitive:** "E017" and "e017" are different employees. The tool matches exactly as given.

4. **The CSV file path is relative to the project root:** The tool will look for `data/expense_claims.csv` relative to where the MCP server runs (the project folder, as set in `mcp_runtime.py`).

5. **No pagination needed:** An employee's full claims history is small enough to return in one response. If an employee had thousands of claims, pagination would be necessary, but that's out of scope for this module.
