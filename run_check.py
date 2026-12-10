#!/usr/bin/env python
"""Run check.py and capture results."""

import subprocess
import sys

print("Running check.py...")
print("="*60)

try:
    result = subprocess.run(
        ["python", "check.py"],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    output = result.stdout + result.stderr
    print(output)
    
    # Check for PASS/FAIL
    if "FAIL" in output:
        print("\n❌ Some checks failed")
        sys.exit(1)
    elif "PASS" in output:
        print("\n✅ All checks passed")
        sys.exit(0)
    else:
        print("\n⚠️  Unclear result")
        sys.exit(2)
        
except Exception as e:
    print(f"Error running check.py: {e}")
    sys.exit(1)
