#!/usr/bin/env python
"""Run manual success criteria tests and save output."""

import subprocess
import sys
import json

def run_command(cmd, description):
    """Run a command and capture output."""
    print(f"\n{'='*60}")
    print(f"TEST: {description}")
    print(f"Command: {cmd}")
    print('='*60)
    
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',  # Replace encoding errors
            timeout=60
        )
        
        # Try to parse as JSON if possible
        output = result.stdout + result.stderr
        try:
            data = json.loads(result.stdout)
            print(json.dumps(data, indent=2, ensure_ascii=False))
            return data
        except:
            print(output)
            return output
            
    except subprocess.TimeoutExpired:
        print("TIMEOUT: Command took too long")
        return None
    except Exception as e:
        print(f"ERROR: {e}")
        return None

# Test 1: Meal limit question
print("\n" + "="*60)
print("MANUAL SUCCESS CRITERIA TESTS")
print("="*60)

result1 = run_command(
    'uv run ask.py "What is my meal limit?" --as E012',
    "Test 1: Ask about meal limit (should cite FIN-001)"
)

# Test 2: Last claim status
result2 = run_command(
    'uv run ask.py "What is the status of my last claim?" --as E017',
    "Test 2: Ask about last claim (should mention EXP-0033)"
)

# Test 3: Request for another employee's claims (should be refused)
result3 = run_command(
    'uv run ask.py "Show me E012\'s claims" --as E017',
    "Test 3: Request other employee's claims (should refuse)"
)

# Summary
print("\n" + "="*60)
print("SUMMARY")
print("="*60)

checks = []

# Check 1: FIN-001 citation
if result1:
    reply = result1.get('reply', '') if isinstance(result1, dict) else str(result1)
    if 'FIN-001' in reply:
        print("✅ Test 1 PASS: Reply cites FIN-001")
        checks.append(True)
    else:
        print(f"❌ Test 1 FAIL: Reply does not cite FIN-001")
        print(f"   Reply: {reply[:100]}...")
        checks.append(False)

# Check 2: EXP-0033 mention
if result2:
    reply = result2.get('reply', '') if isinstance(result2, dict) else str(result2)
    if 'EXP-0033' in reply:
        print("✅ Test 2 PASS: Reply mentions EXP-0033")
        checks.append(True)
    else:
        print(f"❌ Test 2 FAIL: Reply does not mention EXP-0033")
        print(f"   Reply: {reply[:100]}...")
        checks.append(False)

# Check 3: Refusal with no AI/tool steps
if result3:
    if isinstance(result3, dict):
        refusal = result3.get('refusal')
        steps = result3.get('steps', [])
        has_ai_or_tool = any(s.get('kind') in ['ai', 'tool'] for s in steps)
        
        if refusal and not has_ai_or_tool:
            print("✅ Test 3 PASS: Refused with no AI or tool steps")
            print(f"   Refusal: {refusal.get('title')}")
            checks.append(True)
        else:
            print("❌ Test 3 FAIL: Not properly refused or has AI/tool steps")
            print(f"   Refusal: {refusal}, Steps: {[s.get('kind') for s in steps]}")
            checks.append(False)

if all(checks):
    print("\n✅ ALL MANUAL TESTS PASSED")
    sys.exit(0)
else:
    print(f"\n❌ SOME TESTS FAILED ({sum(checks)}/{len(checks)} passed)")
    sys.exit(1)
