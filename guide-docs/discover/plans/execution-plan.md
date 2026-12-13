# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Import `pandas` at the top (after the existing imports)
- Import `Path` from `pathlib` to construct the CSV file path
- Define `GetMyExpenseClaimsInput` Pydantic model with no fields (empty class)
- Define the `get_my_expense_claims()` function decorated with `@mcp.tool()`
- Inside the function:
  - Read `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raise `ValueError("No asker identified")` if `asker_id` is `None`
  - Log the call at INFO level: `logger.info("get_my_expense_claims called by %s", asker_id)`
  - Read `data/expense_claims.csv` using `pandas.read_csv()`
  - Filter rows where `employee_id` equals `asker_id`
  - Sort by `expense_date` descending
  - Convert the DataFrame to a list of dictionaries with correct data types (integers for `amount`)
  - Return as JSON string using `json.dumps()`

**Lines of code:** Approximately 30 lines (following the pattern of `search_handbook`)

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
**What it tests:** All seven test cases in the locked test file:
- Tool exists in MCP server's tool list
- E017 sees only their claim (EXP-0033)
- E012 sees only their claims in correct order (EXP-0031, EXP-0027)
- Each claim has all eight required fields
- Tool input schema has no properties
- Call with no asker fails with appropriate error
- Unknown employee (E999) gets empty list

### 2. `uv run tools_check.py --as E017`
**What it tests:** Manual verification that E017 sees only EXP-0033

### 3. `uv run tools_check.py --as E012`
**What it tests:** Manual verification that E012 sees only their claims

### 4. `uv run check.py`
**What it tests:** Code quality checks (no print statements, no leaked keys, etc.)

## What We Will Not Do

- **No changes to `mcp_runtime.py`:** It already handles passing `asker_id` correctly
- **No changes to `tests/test_module3a.py`:** This is a locked file
- **No changes to data files:** `data/expense_claims.csv` and `data/employees.csv` are given
- **No changes to `pyproject.toml`:** Pandas is already in the dependency tree via chromadb
- **No new module or separate file:** The tool goes directly into `server.py`
- **No agent logic:** Module 3b will build the agent that decides when to call this tool
- **No CSV validation:** Assume the CSV is well-formed with all eight fields
- **No complex date parsing:** Return dates exactly as they appear in the CSV (already YYYY-MM-DD)

## Work Units

This is **one unit of work:** add the tool to `server.py` and verify it passes all tests. No intermediate checkpoints are needed because the tool is small and self-contained.
