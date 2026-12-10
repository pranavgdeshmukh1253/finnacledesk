# Requirement Verification Questions - Module 4

## Question 1: Handling missing or invalid expense_date
When checking the 30-day deadline (FIN-003), what should happen if `expense_date` is missing, empty, or not a valid date format?

**Options:**
- A. Treat it as a manager_review case (safest: anything unclear goes to a person)
- B. Refuse the claim with FIN-003
- C. Assume the tests guarantee a valid date string, don't add defensive code
- D. Other (please describe)

**Recommended:** C - The tests show valid dates, and the prompt says the desk already validates before calling decide_claim()

**Reasoning:** The function signature shows expense_date as a string in YYYY-MM-DD format. The calling code (claim_decision.py) gets it from the claims store, which likely validates it. The tests all use valid dates.

[Answer]: A

---

## Question 2: Vendor normalization details
For duplicate detection (FIN-008), how exactly should vendor names be normalized?

**Options:**
- A. Lowercase and collapse all consecutive whitespace to single space: "Cafe  Aroma " → "cafe aroma"
- B. Lowercase, strip leading/trailing space, collapse internal spaces: "Cafe  Aroma " → "cafe aroma"
- C. Uppercase and strip/collapse spaces: "Cafe  Aroma " → "CAFE AROMA"
- D. Other (please describe)

**Recommended:** A - Simplest and matches the test example (the test shows "CAFE AROMA" matching "Cafe  Aroma ")

**Reasoning:** The docstring says "ignoring capitals and extra spaces". The test uses "CAFE AROMA" in earlier_claims and "Cafe  Aroma " (with trailing space and double space) in the new claim, and expects them to match.

[Answer]:A

---

## Question 3: Order of refusal when multiple rules fail
If a claim is both a duplicate AND past the deadline, the docstring says "duplicate wins". But what if it's also over the meal limit?

**Options:**
- A. FIN-008 (duplicate) always wins if it fails, then FIN-003 (deadline), then meal limit goes to manager_review
- B. Check all three, return the first failure in the order: FIN-001, FIN-003, FIN-008
- C. The docstring says duplicate wins over deadline; since over-limit goes to manager_review (not refused), just follow: duplicate > deadline > anything else
- D. Other (please describe)

**Recommended:** C - The test `test_a_duplicate_wins_over_the_deadline` and the docstring make it clear: duplicates refuse with FIN-008, late claims refuse with FIN-003, anything else (including over-limit) goes to manager_review.

**Reasoning:** A refused decision from FIN-008 or FIN-003 takes priority. Over-limit doesn't refuse; it goes to manager_review.

[Answer]: C

---

## Question 4: Checks array content
Each check must have rule_id, name, checked, and passed. Should there be exactly three checks (one per rule), or can there be more for clarity?

**Options:**
- A. Exactly three checks, one for each of FIN-001, FIN-003, FIN-008
- B. One check per rule that was evaluated (might be less than three if we short-circuit)
- C. Additional checks are fine as long as the three required rules are present
- D. Other (please describe)

**Recommended:** A - The test `test_a_claim_that_passes_all_three_rules_is_approved` asserts exactly three checks with those rule_ids.

**Reasoning:** The test explicitly checks `assert [c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`

[Answer]:A

---

## Question 5: What to report in the "checked" field
The test says each check must say "what was compared". How detailed should this be?

**Options:**
- A. Brief: "₹2,500 against limit ₹2,500 for grade 3"
- B. Structured: "amount=2500, limit=2500, grade=3"
- C. Plain English sentence: "Amount ₹2,500 is within the meal limit of ₹2,500 for grade 3"
- D. Other (please describe)

**Recommended:** C - Matches the style in claim_decision.py's AUTO-001 checks, which use full sentences.

**Reasoning:** The AUTO-001 guardrail checks in claim_decision.py use descriptive sentences like "category read from the receipt: meal". Plain English helps the student learn.

[Answer]:C

---

## Question 6: Date comparison edge case
For the 30-day deadline, the rule says "at most max_age_days old passes (30 days passes, 31 fails)". If today is 2026-12-09 and expense_date is 2026-11-09, how many days old is it?

**Options:**
- A. 30 days (today - expense_date = 30 days)
- B. We calculate (today - expense_date).days which gives 30, so it passes
- C. The test shows 2026-11-09 passes when today is 2026-12-09, confirming 30 days is the boundary
- D. Other (please describe)

**Recommended:** C - The test confirms this

**Reasoning:** `test_thirty_days_old_passes` uses expense_date="2026-11-09" and TODAY=2026-12-09. `test_thirty_one_days_old_is_refused_by_fin_003` uses "2026-11-08". So (today - expense_date).days <= 30 passes.

[Answer]:C

---

## Assumptions

1. **Input validation is done upstream:** The claim dict contains valid, non-empty values for all required fields (employee_id, grade, vendor, expense_date, amount) because claim_decision.py validates them before calling decide_claim().

2. **expense_date format:** Always "YYYY-MM-DD" string format that can be parsed by datetime.date.fromisoformat().

3. **earlier_claims structure:** Each dict in earlier_claims has at least "vendor" and "expense_date" keys, as shown in the tests.

4. **Rules structure:** The rules dict always has the keys "meal_limit" (a dict mapping grade strings to float amounts) and "max_age_days" (an integer).

5. **Return structure:** The function returns a dict with keys "decision" (str), "decided_by" (str), and "checks" (list of dicts). Each check dict has keys "rule_id", "name", "checked", "passed".

6. **No partial matches:** For vendor comparison, we normalize the entire string; we don't do fuzzy matching or substring matching.
