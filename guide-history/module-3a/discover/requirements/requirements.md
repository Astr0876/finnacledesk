# Requirements: Module 3a - Expense Claims Tool

## Goal
Add a tool `get_my_expense_claims` to the FinnacleDesk MCP server that returns an employee's own expense claims as JSON, newest first. This tool enables the AI agent (to be built in module 3b) to answer questions about an employee's claim history without ever being able to access another employee's data.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims where `employee_id` matches the requesting employee, ordered by `expense_date` descending (newest first).

**Test:** Call the tool as E017; verify only claim EXP-0033 is returned. Call as E012; verify only claims EXP-0031 and EXP-0027 are returned, in that order.

### FR2: No input parameters
The tool accepts no arguments. The Pydantic input model has no fields, so the AI model has no way to specify an employee ID or any other filter.

**Test:** Inspect the tool's input schema via MCP; verify the `properties` object is empty.

### FR3: Return complete claim data as JSON
Each claim in the response includes eight fields: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD format), `vendor`, `category`, `amount` (integer rupees), `status`, and `submitted_on` (YYYY-MM-DD format).

**Test:** Call the tool and verify one claim's structure includes all eight fields with correct data types.

### FR4: Read asker from request metadata
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr()`, not from tool arguments. The desk's `mcp_runtime.py` puts it there; the AI model never sees it.

**Test:** Code review confirms `getattr(ctx.request_context.meta, "asker_id", None)` is used.

## Guardrails

### GR1: Refuse calls with no asker
If `asker_id` is missing from the request metadata, the tool raises `ValueError("No asker identified")` before reading any data. This prevents accidental calls that might return all claims or fail silently.

**How enforced:** Check `asker_id` at the start of the tool function. If `None`, raise the error immediately.

**Test:** Call the tool without `asker_id` in the metadata; verify it fails with `isError=True` and the error message contains "asker".

### GR2: No logging to standard output
The MCP server uses standard output for the protocol. Any print statement breaks the connection. All logging goes to standard error via Python's `logging` module.

**How enforced:** Use `logger.info()` and `logger.error()` exclusively. No `print()` calls.

**Test:** Code review confirms no `print()` statements. Verify `uv run check.py` passes (it checks for print statements).

### GR3: Model cannot name an employee
The tool's Pydantic input model has no fields, making it impossible for the AI model to specify whose claims to retrieve. Only the system (via `_meta`) determines the asker.

**How enforced:** Define an empty Pydantic model: `class GetMyExpenseClaimsInput(BaseModel): pass`.

**Test:** Covered by FR2 test.

## Out of Scope
- **Filtering by date range, status, or category:** The tool returns all claims. The AI agent (module 3b) can filter the results when answering questions.
- **Pagination:** An employee's claim history is small (under 100 claims). Return all in one response.
- **Data validation:** Assume the CSV structure is correct (eight fields per row). If the CSV is malformed, let the tool fail.
