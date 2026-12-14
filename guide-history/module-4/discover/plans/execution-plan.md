# Execution plan — Module 4

## Files to change

**`claim_rules.py`** (only file changed in this module)  
Fill in the `decide_claim()` function body. The docstring stays as-is; it defines the contract. Add a helper function `_normalize_vendor()` to handle the case-insensitive, whitespace-normalized vendor comparison. Add another helper `_rupees()` to format amounts for the "checked" field.

The function will:
1. Parse the expense_date string to a datetime.date object
2. Build a set of (normalized_vendor, date) tuples from earlier_claims for O(1) duplicate lookup
3. Check FIN-001: look up the meal limit for the employee's grade, compare amount
4. Check FIN-003: calculate age in days, compare against max_age_days
5. Check FIN-008: normalize the claim's vendor and check if (vendor, date) is in the duplicate set
6. Collect all three checks with their rule_id, name, checked description, and passed boolean
7. Decide outcome: refuse if FIN-008 or FIN-003 failed (FIN-008 takes precedence), manager_review if FIN-001 failed, approved if all passed
8. Return the decision dict

## Tests to write

No new tests. The locked test file `tests/test_module4.py` has 11 tests that fully define the behavior. I'll run these tests to verify the implementation.

## What will not be done

- No changes to `claim_decision.py`, `tests/test_module4.py`, or any other given files
- No new test file (the locked tests are complete)
- No logging, error handling beyond what the tests require
- No configuration files or data files
- No command-line interface additions

This is a focused implementation of one pure function.

