
# Code generation plan — Module 4

## Steps

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str` above `decide_claim()`. It takes a vendor string, splits on whitespace, filters out empty parts, joins with single spaces, and returns lowercase. This normalizes "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all to "cafe aroma".

- [x] **Step 2:** Add helper function `_rupees(amount: float) -> str` to format amounts for the "checked" field. Return ₹1,500 format for whole numbers, ₹2,500.00 format for decimals (matching the pattern in claim_decision.py).

- [x] **Step 3:** In `decide_claim()`, parse the claim's expense_date string to a datetime.date object using `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`. Store as `expense_date`.

- [x] **Step 4:** Build the duplicate detection set. Iterate through `earlier_claims`, normalize each vendor with `_normalize_vendor()`, pair it with the expense_date, and add the tuple to a set called `earlier_set`. This set enables O(1) duplicate lookup.

- [x] **Step 5:** Check FIN-001 (meal limit). Get the grade from `claim["grade"]`. Look it up in `rules["meal_limit"]`. If the grade is not in the dict, the check fails (no limit known). Otherwise, compare `claim["amount"]` against the limit. Build the check dict with rule_id "FIN-001", name "Meal limit for grade", checked showing the formatted amount vs limit and grade, and passed boolean.

- [x] **Step 6:** Check FIN-003 (deadline). Calculate age in days: `(today - expense_date).days`. Compare against `rules["max_age_days"]`. If age > max_age_days, the check fails. Build the check dict with rule_id "FIN-003", name "Claim within 30 days", checked showing the expense date, today, and age in days, and passed boolean.

- [x] **Step 7:** Check FIN-008 (duplicate). Normalize the claim's vendor and pair it with expense_date. Check if the tuple is in `earlier_set`. If found, the check fails. Build the check dict with rule_id "FIN-008", name "Not a duplicate claim", checked showing the vendor and date, and passed boolean.

- [x] **Step 8:** Collect all three checks in a list: `checks = [fin001_check, fin003_check, fin008_check]`.

- [x] **Step 9:** Decide the outcome. If FIN-008 failed (duplicate), return decision "refused" with decided_by "FIN-008". Else if FIN-003 failed (deadline), return decision "refused" with decided_by "FIN-003". Else if FIN-001 failed (meal limit or no limit), return decision "manager_review" with decided_by "". Else all passed, return decision "approved" with decided_by "AUTO-001".

- [x] **Step 10:** Return the dict: `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

- [x] **Step 11:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [x] **Step 12:** Run `uv run pytest` to verify all earlier module tests still pass.

