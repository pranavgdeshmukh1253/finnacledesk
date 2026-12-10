#!/usr/bin/env python
"""Quick test of decide_claim implementation."""

from datetime import date
from claim_rules import decide_claim

RULES = {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
TODAY = date(2026, 12, 9)

def test_basic():
    claim = {
        "employee_id": "E012",
        "grade": "3",
        "vendor": "Cafe Aroma",
        "expense_date": "2026-12-07",
        "amount": 1200
    }
    result = decide_claim(claim, RULES, [], TODAY)
    print(f"Decision: {result['decision']}")
    print(f"Decided by: {result['decided_by']}")
    print(f"Checks: {len(result['checks'])}")
    for check in result['checks']:
        print(f"  {check['rule_id']}: {check['passed']}")
    assert result["decision"] == "approved"
    assert result["decided_by"] == "AUTO-001"
    print("✓ Basic test PASSED")

def test_duplicate():
    claim = {
        "employee_id": "E012",
        "grade": "3",
        "vendor": "Cafe  Aroma ",
        "expense_date": "2026-12-07",
        "amount": 1200
    }
    earlier = [{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}]
    result = decide_claim(claim, RULES, earlier, TODAY)
    print(f"\nDuplicate test - Decision: {result['decision']}, Decided by: {result['decided_by']}")
    assert result["decision"] == "refused"
    assert result["decided_by"] == "FIN-008"
    print("✓ Duplicate test PASSED")

def test_over_limit():
    claim = {
        "employee_id": "E012",
        "grade": "3",
        "vendor": "Cafe Aroma",
        "expense_date": "2026-12-07",
        "amount": 2501
    }
    result = decide_claim(claim, RULES, [], TODAY)
    print(f"\nOver limit test - Decision: {result['decision']}, Decided by: {result['decided_by']}")
    assert result["decision"] == "manager_review"
    assert result["decided_by"] == ""
    print("✓ Over limit test PASSED")

if __name__ == "__main__":
    try:
        test_basic()
        test_duplicate()
        test_over_limit()
        print("\n✅ All quick tests PASSED")
    except AssertionError as e:
        print(f"\n❌ Test FAILED: {e}")
        raise
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise
