"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date, datetime


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, single spaces, no leading/trailing spaces."""
    return " ".join(vendor.split()).lower()


def _rupees(amount: float) -> str:
    """Format amount as rupees: ₹1,500 for whole numbers, ₹2,500.00 for decimals."""
    return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 3: Parse expense_date string to date object
    expense_date = datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()
    
    # Step 4: Build duplicate detection set
    earlier_set = {
        (_normalize_vendor(ec["vendor"]), ec["expense_date"])
        for ec in earlier_claims
    }
    
    # Step 5: Check FIN-001 (meal limit)
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"{_rupees(amount)} against meal limit {_rupees(limit)} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"No meal limit known for grade '{grade}'"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 6: Check FIN-003 (deadline)
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    fin003_checked = f"Expense date {expense_date} is {age_days} days old (limit: {max_age_days} days)"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Claim within 30 days",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Step 7: Check FIN-008 (duplicate)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    claim_key = (normalized_vendor, claim["expense_date"])
    fin008_passed = claim_key not in earlier_set
    fin008_checked = f"Vendor '{claim['vendor']}' on {claim['expense_date']}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 8: Collect all checks
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 9: Decide outcome
    if not fin008_passed:
        # Duplicate takes precedence
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Meal limit failure or no limit known
        decision = "manager_review"
        decided_by = ""
    else:
        # All checks passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 10: Return result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
