# Requirements — Module 4: decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or sent for manager review. The function enforces three finance rules in pure Python with no AI calls, file access, or database queries, making it predictable and easy to test.

## Functional requirements

**FR-1: Check meal limit by grade (FIN-001)**  
The claim amount must be at or under the meal limit for the employee's grade. Grade 1 allows ₹1,500, grade 2 allows ₹2,000, and grade 3 allows ₹2,500. If the grade is not in the rules (empty string or unknown value), send the claim to manager review. If the amount is over the limit, send to manager review.

**FR-2: Check 30-day deadline (FIN-003)**  
The expense date must be at most 30 days old (30 days passes, 31 days fails). Parse the expense_date string (YYYY-MM-DD format) to a date object and compare it with today's date. Calculate the age by subtracting the expense date from today. If the claim is 31 days old or older, refuse it with decided_by "FIN-003".

**FR-3: Detect duplicates (FIN-008)**  
Refuse the claim if an earlier claim from the same employee has the same vendor and expense date. Vendors match case-insensitively with normalized whitespace: "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all match. Build a set of (normalized_vendor, date) pairs from earlier_claims once at the start, so each duplicate check is a single O(1) lookup. If a duplicate is found, refuse with decided_by "FIN-008".

**FR-4: Return decision with checks**  
Return a dict with "decision" (approved, refused, or manager_review), "decided_by" (the rule ID or empty string), and "checks" (a list of three check dicts, one per rule). Each check has rule_id, name, checked (a string showing the actual values compared), and passed (boolean). When multiple rules fail, FIN-008 (duplicate) takes precedence over FIN-003 (deadline); FIN-001 failures go to manager_review, not refusal.

## Guardrails (what must never happen)

**G-1: Never approve unclear cases**  
Anything not clearly passing all three rules must go to manager_review, never to approval. Examples: amount over the limit, no limit known for the grade, any falsy return from a rule check. Only return "approved" with decided_by "AUTO-001" when all three checks pass.

**G-2: Never call external systems**  
The function must remain pure: no AI calls, no file reads, no database queries, no system clock access. Everything needed (rules, earlier claims, today's date) arrives as arguments. This keeps the function fast, testable, and immune to external failures.

**G-3: Never compare dates as strings**  
Parse expense_date to a datetime.date object before comparing with today. String comparison would give wrong results (for example "2026-11-08" > "2026-12-09" as strings).

## How each requirement will be tested

**FR-1 test:** `test_a_claim_that_passes_all_three_rules_is_approved` checks a ₹1,200 claim from grade 3 (under the ₹2,500 limit) passes. `test_exactly_at_the_meal_limit_passes` checks ₹2,500 for grade 3 passes. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` checks ₹2,501 for grade 3 goes to manager_review. `test_the_limit_depends_on_the_grade` checks the limit changes by grade. `test_no_known_limit_for_the_grade_goes_to_the_manager` checks an empty grade goes to manager_review.

**FR-2 test:** `test_thirty_days_old_passes` checks 2026-11-09 (exactly 30 days before 2026-12-09) passes. `test_thirty_one_days_old_is_refused_by_fin_003` checks 2026-11-08 (31 days old) is refused with decided_by "FIN-003".

**FR-3 test:** `test_a_duplicate_is_refused_by_fin_008` checks "Cafe  Aroma " on 2026-12-07 matches earlier claim "CAFE AROMA" on the same date, refused with decided_by "FIN-008". `test_same_vendor_on_another_day_is_not_a_duplicate` checks the same vendor on a different date passes.

**FR-4 test:** `test_a_duplicate_wins_over_the_deadline` checks when both FIN-003 and FIN-008 fail, decided_by is "FIN-008". `test_each_check_says_what_was_compared` verifies each check has a "checked" field showing what was compared, and "passed" is a boolean.

**Guardrails test:** G-1 is enforced by FR-1 tests (over limit and no limit go to manager_review). G-2 is verified by the function signature and tests running without external dependencies. G-3 is enforced by FR-2 tests comparing dates correctly.

