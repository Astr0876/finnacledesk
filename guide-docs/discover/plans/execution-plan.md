# Module 5 — Execution plan

## File changed

| File | Action |
|---|---|
| `links.py` | Fill in the four functions — the only file that changes |

No other file is added or modified. The given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) are used as-is.

---

## Work, in order

### Step 1 — `sign(payload, key)`
Add two imports at the top of `links.py` (`hmac` and `hashlib`). Implement `sign()` using `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`.

### Step 2 — `make_token(claim_id, decision, expires_at, key)`
Join the first three parts with dots to form the payload, call `sign()`, then return all four parts joined by dots.

### Step 3 — `check_token(token, key, now)`
Split the token on `"."`. Validate in order:
1. Form: exactly four parts; part 0 matches `re.fullmatch(r"EXP-\d+", ...)`, part 1 is `"approve"` or `"reject"`, part 2 is all digits, part 3 is exactly 64 hex characters.
2. Signature: recompute `sign()` over the first three parts and compare with `hmac.compare_digest`.
3. Expiry: return `"expired"` if `now >= int(part 2)`.
4. Return `"ok"`.

### Step 4 — `record_decision(conn, claim_id, new_status)`
Execute one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. Return `cursor.rowcount == 1`. Do not commit.

---

## Tests to run

| Command | What it checks |
|---|---|
| `uv run pytest tests/test_module5.py` | All eight locked tests for the four functions |
| `uv run pytest` | Every test from all modules (no regressions) |
| `uv run approvals.py list` | A waiting claim with Approve and Reject links |
| `uv run approvals.py decide "<approve link>"` | "Decision recorded: approved"; second run prints "Decision already recorded" |
| `uv run check.py` | Full project check passes |

---

## What I will not do

- I will not change `approvals.py`, `approval_pages.py`, or any test file.
- I will not add logging or print statements.
- I will not add helper functions outside `links.py`.
- I will not build anything beyond the four functions the prompt asks for.
