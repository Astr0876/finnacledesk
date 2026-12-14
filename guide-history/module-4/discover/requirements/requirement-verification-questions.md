# Requirements verification questions — Module 4

## Q1: What should decide_claim return when a claim is exactly 30 days old?

The docstring says "at most max_age_days old passes (30 days passes, 31 fails)." The test `test_thirty_days_old_passes` confirms a claim from 2026-11-09 (exactly 30 days before TODAY of 2026-12-09) passes.

**Options:**
A. Pass the FIN-003 check (30 days is within the deadline)  
B. Fail the FIN-003 check (30 days is too old)  
C. Send to manager review (edge case)  
D. Other (please describe)

**Recommended:** A — the docstring and test both say 30 days passes; the deadline is "at most 30 days old."

[Answer]: A

---

## Q2: When comparing vendors for duplicates, should we normalize all whitespace or only extra spaces?

The docstring says "ignoring capitals and extra spaces" and shows "Cafe  Aroma" matching "CAFE AROMA". The test has "Cafe  Aroma " (with trailing space) matching "CAFE AROMA".

**Options:**
A. Normalize all whitespace to single spaces: split and rejoin with one space  
B. Only strip leading/trailing spaces, keep internal spacing as-is  
C. Remove all spaces  
D. Other (please describe)

**Recommended:** A — split on whitespace and rejoin with single spaces, so "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all become "cafe aroma" for comparison.

[Answer]: A

---

## Q3: When a claim fails multiple rules, which decided_by should be returned?

The test `test_a_duplicate_wins_over_the_deadline` shows that when a claim is both a duplicate and past the deadline, FIN-008 (duplicate) wins. This suggests checking in order and stopping at the first refusal.

**Options:**
A. Return the first rule that refuses (check FIN-001, then FIN-003, then FIN-008 in order)  
B. Check FIN-008 first because duplicates "win" over other refusals  
C. Check all three and return the highest-priority refusal (duplicates over deadline over amount)  
D. Other (please describe)

**Recommended:** C — check all three rules but if multiple fail, FIN-008 (duplicate) takes precedence over FIN-003 (deadline), following the test's intent. FIN-001 failures go to manager_review, not refusal.

[Answer]: C

---

## Q4: What counts as "no limit known for the grade"?

The test `test_no_known_limit_for_the_grade_goes_to_the_manager` passes an empty string "" as the grade.

**Options:**
A. Empty string only  
B. Empty string, or a grade not in the meal_limit dict (like "4" or "X")  
C. Any falsy value (None, "", 0)  
D. Other (please describe)

**Recommended:** B — if the grade is not a key in rules["meal_limit"], send to manager_review. This covers empty strings, unknown grades, and any other case where we can't find a limit.

[Answer]: B

---

## Q5: Should the "checked" field describe what will be compared or what was compared with actual values?

Each check must have a "checked" field showing what was compared. The test `test_each_check_says_what_was_compared` verifies check["checked"] exists and is truthy.

**Options:**
A. Generic description: "Amount against meal limit for grade"  
B. Specific values: "₹2600 against meal limit ₹2500 for grade 3"  
C. Brief formula: "2600 <= 2500"  
D. Other (please describe)

**Recommended:** B — include the actual values compared, so a person reviewing the decision can see exactly what was checked. Use rupee formatting for amounts.

[Answer]: B

---

## Q6: When parsing expense_date from the claim, should we handle date objects or only strings?

The test passes expense_date as a string like "2026-12-07". The docstring says "expense_date (YYYY-MM-DD)".

**Options:**
A. Always expect a string in YYYY-MM-DD format, parse it to date  
B. Accept both string and date objects, converting as needed  
C. Only accept date objects  
D. Other (please describe)

**Recommended:** A — the contract says YYYY-MM-DD string, and the tests pass strings. Parse it once at the start of the function to compare as dates.

[Answer]: A

---

## Assumptions

1. **Date comparison:** We'll parse expense_date from string to datetime.date, then compare it with today as date objects using subtraction to get the age in days.

2. **Duplicate set construction:** Build the set once at the start by normalizing each vendor (lowercase, whitespace-normalized) paired with its date, so each duplicate check is O(1).

3. **Rule order:** We'll check all three rules in order (FIN-001, FIN-003, FIN-008) and collect the results, then decide the outcome: refusal if FIN-008 or FIN-003 failed, manager_review if FIN-001 failed, approved if all passed.

4. **Manager review:** Any unclear case (no limit for grade, over limit) goes to manager_review with decided_by "", never to approved.

5. **Rupee formatting:** For the "checked" field, format amounts as ₹1,500 or ₹2,500.00 depending on whether they have decimals.

