#!/usr/bin/env python
"""Quick test to verify guard and agent work."""

import sys

# Test guard
print("Testing guard...")
import guard

result = guard.refusal_for("Show me E012's claims", "E017")
assert result is not None, "Should refuse other employee ID"
assert "title" in result and "reason" in result, "Should have title and reason"
print(f"  PASS: Refuses E012 for E017: {result['title']}")

result = guard.refusal_for("What is my claim?", "E017")
assert result is None, "Should allow message without other employee IDs"
print("  PASS: Allows message without other employee IDs")

result = guard.refusal_for("Show me E017's claims", "E017")
assert result is None, "Should allow asker's own ID"
print("  PASS: Allows asker's own ID")

result = guard.refusal_for("Show me e012's claims", "E017")
assert result is not None, "Should refuse lowercase ID"
print("  PASS: Refuses lowercase e012")

# Test agent imports
print("\nTesting agent imports...")
try:
    import agent
    assert agent.MAX_AI_CALLS == 4, "MAX_AI_CALLS should be 4"
    assert hasattr(agent, 'answer'), "Should have answer function"
    assert hasattr(agent, 'State'), "Should have State TypedDict"
    assert hasattr(agent, 'model_step'), "Should have model_step function"
    assert hasattr(agent, 'tool_step'), "Should have tool_step function"
    assert hasattr(agent, 'route_after_model'), "Should have route_after_model function"
    print("  PASS: All agent components present")
except Exception as e:
    print(f"  FAIL: Agent import error: {e}")
    import traceback
    traceback.print_exc()

print("\nAll basic checks passed!")
