#!/usr/bin/env python
"""Manually run all tests from test_module4.py to verify implementation."""

from datetime import date
from claim_rules import decide_claim

RULES = {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
TODAY = date(2026, 12, 9)

def claim(amount=1200, expense_date="2026-12-07", vendor="Cafe Aroma", grade="3"):
    return {"employee_id": "E012", "grade": grade, "vendor": vendor, "expense_date": expense_date, "amount": amount}

def decide(c, earlier=()):
    return decide_claim(c, RULES, list(earlier), TODAY)

passed = 0
failed = 0

def test(name, fn):
    global passed, failed
    try:
        fn()
        print(f"✓ {name}")
        passed += 1
    except AssertionError as e:
        print(f"✗ {name}: {e}")
        failed += 1
    except Exception as e:
        print(f"✗ {name}: ERROR - {e}")
        failed += 1

def test_a_claim_that_passes_all_three_rules_is_approved():
    result = decide(claim())
    assert (result["decision"], result["decided_by"]) == ("approved", "AUTO-001"), f"Got {result['decision']}, {result['decided_by']}"
    assert [c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]
    assert all(c["passed"] for c in result["checks"])

def test_exactly_at_the_meal_limit_passes():
    assert decide(claim(amount=2500))["decision"] == "approved"

def test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval():
    result = decide(claim(amount=2501))
    assert (result["decision"], result["decided_by"]) == ("manager_review", "")
    assert not result["checks"][0]["passed"]

def test_the_limit_depends_on_the_grade():
    assert decide(claim(amount=1800, grade="1"))["decision"] == "manager_review"
    assert decide(claim(amount=1800, grade="2"))["decision"] == "approved"

def test_no_known_limit_for_the_grade_goes_to_the_manager():
    assert decide(claim(grade=""))["decision"] == "manager_review"

def test_thirty_days_old_passes():
    assert decide(claim(expense_date="2026-11-09"))["decision"] == "approved"

def test_thirty_one_days_old_is_refused_by_fin_003():
    result = decide(claim(expense_date="2026-11-08"))
    assert (result["decision"], result["decided_by"]) == ("refused", "FIN-003")

def test_a_duplicate_is_refused_by_fin_008():
    earlier = [{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}]
    result = decide(claim(vendor="Cafe  Aroma "), earlier)
    assert (result["decision"], result["decided_by"]) == ("refused", "FIN-008")

def test_same_vendor_on_another_day_is_not_a_duplicate():
    earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-12-02"}]
    assert decide(claim(), earlier)["decision"] == "approved"

def test_a_duplicate_wins_over_the_deadline():
    earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-11-01"}]
    assert decide(claim(expense_date="2026-11-01"), earlier)["decided_by"] == "FIN-008"

def test_each_check_says_what_was_compared():
    for check in decide(claim(amount=2600))["checks"]:
        assert check["checked"] and isinstance(check["passed"], bool)

if __name__ == "__main__":
    print("Running all test_module4.py tests manually...")
    print("=" * 60)
    
    test("test_a_claim_that_passes_all_three_rules_is_approved", test_a_claim_that_passes_all_three_rules_is_approved)
    test("test_exactly_at_the_meal_limit_passes", test_exactly_at_the_meal_limit_passes)
    test("test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval", test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval)
    test("test_the_limit_depends_on_the_grade", test_the_limit_depends_on_the_grade)
    test("test_no_known_limit_for_the_grade_goes_to_the_manager", test_no_known_limit_for_the_grade_goes_to_the_manager)
    test("test_thirty_days_old_passes", test_thirty_days_old_passes)
    test("test_thirty_one_days_old_is_refused_by_fin_003", test_thirty_one_days_old_is_refused_by_fin_003)
    test("test_a_duplicate_is_refused_by_fin_008", test_a_duplicate_is_refused_by_fin_008)
    test("test_same_vendor_on_another_day_is_not_a_duplicate", test_same_vendor_on_another_day_is_not_a_duplicate)
    test("test_a_duplicate_wins_over_the_deadline", test_a_duplicate_wins_over_the_deadline)
    test("test_each_check_says_what_was_compared", test_each_check_says_what_was_compared)
    
    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    
    if failed > 0:
        sys.exit(1)
    else:
        print("\n✅ All 11 tests PASSED")
