# Requirement Verification Questions: Module 3a

## Question 1: Empty input validation approach
How should we validate that the tool accepts no inputs?

A) Create an empty Pydantic model class (no fields defined)  
B) Use `BaseModel` directly without subclassing  
C) Pass `None` as the input type  
D) Other (please describe)

**Recommended:** A - An empty Pydantic model makes the intent explicit and follows the pattern of `SearchHandbookInput` in the existing code.

[Answer]:

---

## Question 2: Error handling for missing asker
When `asker_id` is `None`, what error should we raise?

A) `ValueError` with message "No asker_id provided in request meta"  
B) `RuntimeError` with message "Missing asker_id in request context"  
C) A custom exception specific to authentication  
D) Other (please describe)

**Recommended:** A - `ValueError` is semantically correct (invalid input to the function) and clear for debugging.

[Answer]:

---

## Question 3: Handling unknown employee IDs
When an employee ID in the meta doesn't exist in employees.csv, what should happen?

A) Return an empty list (no claims found)  
B) Raise an error saying the employee doesn't exist  
C) Log a warning and return an empty list  
D) Other (please describe)

**Recommended:** A - The test `test_an_unknown_employee_gets_no_claims` expects an empty list, treating it as "no claims for this person" rather than an error.

[Answer]:

---

## Question 4: Date sorting for "newest first"
Which field should we sort by to get newest first?

A) `expense_date` (when the expense occurred)  
B) `submitted_on` (when the claim was submitted)  
C) Sort by both: `submitted_on` primary, `expense_date` secondary  
D) Other (please describe)

**Recommended:** B - `submitted_on` represents when the claim entered the system, which is the most natural meaning of "newest" from an employee's perspective checking their submissions.

[Answer]:

---

## Question 5: CSV reading approach
How should we read the CSV files?

A) Use Python's `csv.DictReader` for simple parsing  
B) Use `pandas` if it's already in dependencies  
C) Read as plain text and parse manually  
D) Other (please describe)

**Recommended:** A - `csv.DictReader` is in the standard library, simple, and appropriate for the small dataset. Only add pandas if it's already a dependency for other reasons.

[Answer]:

---

## Question 6: Field data types in returned JSON
How should numeric and date fields be formatted in the JSON response?

A) All fields as strings exactly as they appear in CSV  
B) Parse dates to Python date objects, amounts to floats, then serialize  
C) Parse and validate types but keep as strings in JSON  
D) Other (please describe)

**Recommended:** A - Keep it simple: return strings as-is from the CSV. The tool description will specify formats (YYYY-MM-DD, rupees), and the AI model can interpret them. The test expects `claim["expense_date"] == "2026-12-07"` as a string.

[Answer]:

---

## Assumptions

1. **CSV file location**: The CSV files are at `data/expense_claims.csv` and `data/employees.csv` relative to the project root (same folder as `server.py`'s parent).

2. **CSV structure is stable**: The column names in the CSV match exactly what's in the test expectations: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

3. **No concurrent modifications**: The CSV files won't be modified while the server is reading them (acceptable for a laptop development tool).

4. **Character encoding**: CSV files are UTF-8 encoded.

5. **One employee per request**: Each request has at most one `asker_id` - no multi-user scenarios.

Please review these questions and assumptions. Answer each question or note if the recommendation is acceptable.
