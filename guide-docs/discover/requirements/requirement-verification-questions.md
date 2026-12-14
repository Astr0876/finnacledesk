# Module 5 — Requirement verification questions

The contract for all four functions is already written in the docstrings of `links.py` and confirmed by `tests/test_module5.py`. The questions below cover the two small points where the contract is silent or could be read more than one way.

---

## Q1 — Token validation order in `check_token()`

When a token arrives, three things could be wrong: bad form (wrong number of parts, bad decision word, non-hex signature), wrong signature, or past expiry. The tests show that a bad-form token is `"invalid"` and a past-expiry token is `"expired"`, but they don't pin down the order when *both* are wrong (e.g. a token with a bad form whose expiry has also passed).

**Recommended: A** — Check form first, then signature, then expiry. That way a garbled token always returns `"invalid"` regardless of its expiry field, which may not even be a valid number.

- A ✅ Form → Signature → Expiry (recommended)
- B Expiry → Form → Signature
- C Signature → Expiry → Form
- D Other (please describe)

[Answer]: A

---

## Q2 — What counts as a valid claim-ID format in `check_token()`?

The docstring says "claim IDs look like EXP-0035". The token pattern in `approvals.py` uses `EXP-\d+`. The tests only use `EXP-NNNN`-style IDs.

**Recommended: A** — Accept any string matching `EXP-` followed by one or more digits, consistent with the regex already in `approvals.py`.

- A ✅ `EXP-` + one or more digits (recommended)
- B `EXP-` + exactly four digits
- C Any non-empty string with no dots (dots would break the token format)
- D Other (please describe)

[Answer]: A

---

## Assumptions I am already making

(These match the given files and the locked tests exactly; I list them so you can correct anything that surprises you.)

1. **`sign()`** uses `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`.
2. **`make_token()`** joins the four parts with dots: `claim_id + "." + decision + "." + str(expires_at) + "." + sign(...)`.
3. **`check_token()`** splits on `"."` and expects exactly four parts after the split (the claim ID itself contains a hyphen, not a dot, so splitting on `"."` gives four clean parts).
4. **`record_decision()`** does exactly one `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` and returns `conn.execute(...).rowcount == 1`. No commit is issued.
5. Only **`links.py`** changes. No other file is touched.
