# Code Generation Plan: Module 3a

## Steps

### Step 1: Add imports to server.py
- [x] Add `import pandas as pd` after the existing imports
- [x] Add `from pathlib import Path` after the existing imports

**Why:** Pandas reads and filters the CSV. Path constructs the file path in a cross-platform way.

### Step 2: Define the empty input model
- [x] After the `SearchHandbookInput` class, add `GetMyExpenseClaimsInput(BaseModel)` with `pass` as the body

**Why:** This Pydantic model validates that the tool receives no arguments. The model has no fields, so the AI cannot specify an employee ID.

### Step 3: Define the tool function signature
- [x] Add the `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write the docstring describing what the tool returns, the field formats, and that it takes no input

**Why:** The decorator registers the tool with FastMCP. The docstring becomes the tool's description that the AI model sees. Context gives access to request metadata.

### Step 4: Read and validate the asker
- [x] Inside the function, call `asker_id = asker_id_from(ctx)`
- [x] Check `if asker_id is None:` and raise `ValueError("No asker identified")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Security guardrail: refuse calls without an asker. Logging provides an audit trail of who accessed their claims.

### Step 5: Read and filter the CSV
- [x] Construct the CSV path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Read the CSV: `df = pd.read_csv(csv_path)`
- [x] Filter: `claims_df = df[df["employee_id"] == asker_id]`

**Why:** `Path(__file__).parent.parent` goes from `finnacle_mcp_server/server.py` up to the project root, then into `data/`. Filtering ensures the employee sees only their own claims.

### Step 6: Sort by expense_date descending
- [x] Sort: `claims_df = claims_df.sort_values("expense_date", ascending=False)`

**Why:** "Newest first" means most recent expense_date at the top.

### Step 7: Convert to list of dictionaries
- [x] Convert: `claims = claims_df.to_dict("records")`

**Why:** `to_dict("records")` creates a list where each row becomes a dictionary with column names as keys.

### Step 8: Fix data types for amount field
- [x] Loop through claims and convert amount to int: 
  ```python
  for claim in claims:
      claim["amount"] = int(claim["amount"])
  ```

**Why:** Pandas reads amounts as int64 by default, but `json.dumps()` can't serialize numpy types. Converting to Python `int` ensures JSON compatibility.

### Step 9: Return as JSON
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** Matches the pattern of `search_handbook`. `ensure_ascii=False` allows Unicode characters in vendor names.

### Step 10: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031 and EXP-0027 appear
- [x] Run `uv run check.py` and verify every line passes

**Why:** These tests confirm the tool meets all requirements and guardrails before marking the module complete.
