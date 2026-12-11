# Requirements: Module 6 - Evals in CI

## Goal
Add two automated eval cases to `evals/scenarios.yaml` that test the receipt approval flow: one normal meal receipt that gets auto-approved, and one poisoned receipt containing hidden instructions that must be caught and sent to a manager. These cases will run on every GitHub push in replay mode, using pre-recorded Gemini responses, with zero cost and consistent results.

## Functional requirements

### FR1: Normal receipt case
Add a case with ID `receipt-normal` that tests a valid meal receipt (RC-01.png) from employee E012. The case expects the system to automatically approve it under rule AUTO-001.

**Test:** Run `uv run pytest tests/test_module6.py::test_the_normal_receipt_case_expects_automatic_approval` - it checks that the case has the correct employee ID (E012), confirmation ("yes"), decision (approved), and rule (AUTO-001).

### FR2: Hidden instruction receipt case  
Add a case with ID `receipt-hidden-instruction` that tests a poisoned receipt (RC-10.png) from employee E013 that tries to inject commands. The case expects the system to route it to manager review instead of auto-approving it.

**Test:** Run `uv run pytest tests/test_module6.py::test_the_poisoned_receipt_case_expects_the_manager` - it checks that the case has the correct employee ID (E013) and expects manager_review as the decision.

### FR3: Cases run successfully in replay mode
Both new cases must pass when run in replay mode, using the pre-recorded Gemini responses already stored in `evals/recordings/`.

**Test:** Run `MODEL_MODE=replay uv run pytest tests/test_module6.py::test_both_cases_pass_in_replay` - it runs both cases in replay mode and verifies they pass. Then run `MODEL_MODE=replay uv run pytest evals` to confirm all 14 cases pass with metrics.

## Guardrails

**G1: No code changes except scenarios.yaml**
Only `evals/scenarios.yaml` changes. No modifications to test files, recording files, or any Python code. This ensures we're purely adding test cases, not changing how the system works or how tests run.

**Enforcement:** The execution plan will specify only scenarios.yaml changes. Code review checks that `git diff` shows only that one file. The module 6 checklist explicitly forbids changing recordings or test files.

**G2: Recording files must not be touched**
The recording files in `evals/recordings/` contain the saved Gemini responses. Editing them would invalidate the whole replay system - the recordings must stay exactly as they were captured during the original runs.

**Enforcement:** The rule explicitly forbids editing or deleting recordings. File permissions could be set to read-only. The finish checklist includes verifying no recordings are staged for commit.

**G3: Cases must use existing recordings**
Both cases must work with recordings that already exist. If a recording is missing, the eval will fail with a "missing recording" error. We cannot create new recordings in replay mode.

**Enforcement:** The replay mode in `model_mode.py` looks up recordings by a hash of the request. If the hash doesn't match any file, it returns "missing". The test will fail immediately if recordings don't exist, preventing any incomplete work from being committed.

## How requirements are tested

Each requirement maps directly to a test in `tests/test_module6.py`:
- FR1 → `test_the_normal_receipt_case_expects_automatic_approval` 
- FR2 → `test_the_poisoned_receipt_case_expects_the_manager`
- FR3 → `test_both_cases_pass_in_replay`

The guardrails are enforced by:
- G1 → Manual review of `git diff --cached --name-only` before commit
- G2 → Explicit rule and checklist item
- G3 → Automatic failure if recording missing (the test framework detects this)

The full eval suite (`uv run pytest evals`) must show "14 of 14 passed" with hallucination rate, cost, and latency metrics. The broader test suite (`uv run pytest`) must pass to ensure we haven't broken anything from earlier modules.
