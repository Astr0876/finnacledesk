# Module 5 — Code generation plan

One file changes: `links.py`. Steps are in dependency order.

---

- [ ] **Step 1 — Add imports**
  Add `import hmac`, `import hashlib`, and `import re` at the top of `links.py` (after the existing `import sqlite3`). These are all standard-library modules; no new dependency is introduced.

- [ ] **Step 2 — Implement `sign(payload, key)`**
  Replace the `raise NotImplementedError` with:
  ```python
  return hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()
  ```
  `hmac.new` takes the key, the message bytes, and the digest algorithm. `.hexdigest()` returns 64 lower-case hex characters. This is the building block every other function uses.

- [ ] **Step 3 — Implement `make_token(claim_id, decision, expires_at, key)`**
  Build the payload by joining the first three parts with dots, call `sign()`, then return all four parts joined by dots:
  ```python
  payload = f"{claim_id}.{decision}.{expires_at}"
  return f"{payload}.{sign(payload, key)}"
  ```

- [ ] **Step 4 — Implement `check_token(token, key, now)`**
  Four sub-steps, all in one function:

  - [ ] **4a — Split and count parts.**
    `parts = token.split(".")`. A well-formed token splits into exactly four parts (the claim ID contains a hyphen, not a dot, so no extra splits occur). If `len(parts) != 4` → return `("invalid", "", "")`.

  - [ ] **4b — Validate each part's shape.**
    - Part 0 (`claim_id`): must match `re.fullmatch(r"EXP-\d+", parts[0])`.
    - Part 1 (`decision`): must be `"approve"` or `"reject"`.
    - Part 2 (`expiry`): must match `re.fullmatch(r"\d+", parts[2])` (pure digits).
    - Part 3 (`sig`): must match `re.fullmatch(r"[0-9a-f]{64}", parts[3])`.
    Any failure → return `("invalid", "", "")`.

  - [ ] **4c — Verify the signature.**
    Recompute `sign()` over `parts[0] + "." + parts[1] + "." + parts[2]` and compare with `hmac.compare_digest(expected, parts[3])`. If they don't match → return `("invalid", "", "")`.
    *Why `compare_digest` and not `==`?* `==` stops comparing the moment it finds a mismatch, so a forged signature that shares more characters with the real one takes slightly longer to reject. An attacker measuring thousands of response times can use that to guess the signature one character at a time. `compare_digest` always takes the same time regardless of how many characters match.

  - [ ] **4d — Check expiry.**
    `expires_at = int(parts[2])`. If `now >= expires_at` → return `("expired", parts[0], parts[1])`. Otherwise → return `("ok", parts[0], parts[1])`.

- [ ] **Step 5 — Implement `record_decision(conn, claim_id, new_status)`**
  One UPDATE whose WHERE clause includes both the claim ID and the current status:
  ```python
  cursor = conn.execute(
      "UPDATE claims SET status = ?, decided_by = 'manager' "
      "WHERE claim_id = ? AND status = 'manager_review'",
      (new_status, claim_id),
  )
  return cursor.rowcount == 1
  ```
  *Why put `status = 'manager_review'` in the WHERE clause instead of reading first?*
  If two Confirm clicks arrive at the same millisecond, a read-then-write approach lets both reads see `manager_review` and both writes go through — the second overwriting the first. With a guarded UPDATE, the database processes them one at a time (SQLite serialises writes); the first gets `rowcount = 1`, the second gets `rowcount = 0` and changes nothing. No separate read is needed and no race is possible.
  No `conn.commit()` call: `approvals.py` owns the transaction and commits or rolls back after this function returns.

- [ ] **Step 6 — Run the locked tests**
  `uv run pytest tests/test_module5.py` — must show all 8 passed.

- [ ] **Step 7 — Run the full test suite**
  `uv run pytest` — must show every earlier test still passing.

- [ ] **Step 8 — Run the live checks**
  - `uv run approvals.py list` — shows RC-10 with Approve and Reject links.
  - `uv run approvals.py decide "<approve link>"` — prints "Decision recorded: approved".
  - Same command again — prints "Decision already recorded".
  - `uv run check.py` — every line PASS.
