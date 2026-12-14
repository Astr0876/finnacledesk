# Module 5 — Requirements

## Goal

Fill in the four functions in `links.py` so that the manager can approve or reject a waiting claim by clicking a signed link and pressing Confirm, with two guarantees enforced in code: a link cannot be forged or altered, and only the first click on a link counts.

---

## Functional requirements

### FR-1 — HMAC-SHA256 signature (`sign()`)
`sign(payload, key)` returns the HMAC-SHA256 of the UTF-8-encoded payload, using `key`, as exactly 64 lower-case hexadecimal characters.
**Test:** `sign("EXP-0035.approve.1800172800", KEY)` equals the fixed value in `test_the_signature_is_hmac_sha256_in_hex`.

### FR-2 — Token structure (`make_token()`)
`make_token(claim_id, decision, expires_at, key)` returns the four parts joined by dots: `claim_id.decision.expires_at.signature`, where the signature is `sign()` over the first three parts joined by dots.
**Test:** `test_a_good_link_works` checks the prefix and dot count.

### FR-3 — Token validation (`check_token()`)
`check_token(token, key, now)` returns a 3-tuple `(outcome, claim_id, decision)`.

Validation runs in this order:

1. **Form** — the token must split into exactly four parts on `"."`. Part 0 must match `EXP-\d+`. Part 1 must be `"approve"` or `"reject"`. Part 2 must be all digits. Part 3 must be exactly 64 hexadecimal characters. If any check fails → `("invalid", "", "")`.
2. **Signature** — recompute `sign()` over the first three parts and compare with `hmac.compare_digest` (never `==`). If it doesn't match → `("invalid", "", "")`.
3. **Expiry** — if `now >= expires_at` → `("expired", claim_id, decision)`.
4. Otherwise → `("ok", claim_id, decision)`.

**Tests:** `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, `test_an_expired_link_is_refused`.

### FR-4 — First-click wins (`record_decision()`)
`record_decision(conn, claim_id, new_status)` issues one UPDATE:

```sql
UPDATE claims
SET status = ?, decided_by = 'manager'
WHERE claim_id = ? AND status = 'manager_review'
```

It returns `True` if exactly one row changed (this click was first) and `False` if zero rows changed (the claim was already decided or doesn't exist). It does **not** commit — `approvals.py` owns the transaction.

**Tests:** `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, `test_a_claim_that_is_not_waiting_is_never_changed`.

---

## Guardrails — what must never happen

| What must never happen | How the code prevents it |
|---|---|
| A forged or altered link is accepted | Every token carries an HMAC-SHA256 signature; a single changed character produces a different signature, which `hmac.compare_digest` rejects |
| Timing attack reveals how much of a forged signature was right | Signatures are always compared with `hmac.compare_digest`, never `==` |
| Two simultaneous clicks both record a decision | The UPDATE's `WHERE status = 'manager_review'` clause means only one of them changes a row; the other gets `rowcount = 0` |
| A read-then-write race lets two concurrent clicks both pass | There is no separate read; the guard is in the WHERE clause of the single UPDATE |
| The signing key leaks into code, logs or git | The key lives only in `data/approval.key` (already in `.gitignore`); it is never printed or logged |

---

## Scope

Only `links.py` changes. All other given files are used as-is.
