# Requirement Verification Questions: Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should it include the rule's own heading line (e.g., "### FIN-001 Meals")?

**Options:**
A. Yes, include the heading in the text field  
B. No, the text starts after the heading (recommended)  
C. Include it in full_content only, not in text  
D. Other (please describe)

**Recommendation:** B — The heading is already captured in rule_id and title, so the text field should contain only the rule's content paragraph(s). The full_content field will combine them as "{rule_id} {title}\n\n{text}" for embedding.

[Answer]: B

---

## Question 2: Whitespace in rule text
How should leading/trailing whitespace and blank lines be handled in each rule's text?

**Options:**
A. Keep all whitespace exactly as it appears  
B. Strip leading/trailing spaces and normalize internal spacing (recommended)  
C. Remove all blank lines completely  
D. Other (please describe)

**Recommendation:** B — Strip outer whitespace with .strip() so each rule's text is clean, but preserve the structure of the content itself (paragraph breaks, bullet lists, etc.).

[Answer]:A

---

## Question 3: Search score boundary enforcement
The score must be "kept between 0 and 1". Should we clamp negative distances or values above 1?

**Options:**
A. Yes, use max(0, min(1, score)) to enforce [0, 1] range (recommended)  
B. No, trust that cosine distance is always in [0, 1] range  
C. Raise an error if score falls outside [0, 1]  
D. Other (please describe)

**Recommendation:** A — Defensive programming. Even if cosine distance should theoretically be in [0, 1], clamping ensures the guarantee holds if Chroma returns unexpected values due to numerical precision or edge cases.

[Answer]:A

---

## Question 4: Rule ID extraction in found_rule_ids()
The rule ID pattern is `\b[A-Z]+-\d{3}\b` (e.g., FIN-001). Should we match this case-sensitively?

**Options:**
A. Yes, match only uppercase patterns exactly as defined (recommended)  
B. No, match case-insensitively (e.g., accept "fin-001")  
C. Normalize all IDs to uppercase before matching  
D. Other (please describe)

**Recommendation:** A — The handbook uses uppercase rule IDs consistently (FIN-001, AUTO-001, etc.). Matching case-sensitively prevents false positives and matches the given RULE_ID pattern in handbook_search.py.

[Answer]: A

---

## Question 5: Duplicate rule IDs in reply
If Gemini's reply mentions the same rule ID multiple times (e.g., "FIN-001 says... see also FIN-001"), should found_rule_ids() return it once or multiple times?

**Options:**
A. Return each ID only once, in order of first mention (recommended)  
B. Return every occurrence, allowing duplicates  
C. Return in alphabetical order, deduplicated  
D. Other (please describe)

**Recommendation:** A — The function returns "the rule IDs... in the order the reply first names them", which implies deduplication and preserving first-mention order. This matches how citations are displayed (each rule appears once).

[Answer]: A

---

## Question 6: Empty search results
If the handbook search returns no passages (edge case), what should search() return?

**Options:**
A. Return an empty list [] (recommended)  
B. Return None  
C. Raise an exception  
D. Other (please describe)

**Recommendation:** A — An empty list is the natural return type for "zero results" and matches the function's signature `List[dict]`. The handler already handles empty passage lists gracefully.

[Answer]:A

---

## Assumptions

1. **Handbook structure is stable:** The handbook follows the pattern seen in the saved file, with rules starting with `### **RULE-ID Title**` headings and ending at the next heading or end of file.

2. **Chroma query works as documented:** The collection's `.query()` method returns a dict with 'ids', 'distances', 'metadatas', and 'documents' keys, with matching indices.

3. **No nested headings within rules:** A rule's text contains no heading lines (###) of its own; the next ### always starts a new rule or section.

4. **TOP_K is sufficient:** The constant TOP_K = 5 provides enough context for most questions without overwhelming Gemini or exceeding token limits.

5. **Rule IDs in reply are well-formed:** When Gemini cites a rule, it uses the exact format (e.g., "FIN-001") that matches the RULE_ID pattern.

6. **Passage metadata is complete:** Every passage returned by Chroma includes all required fields (rule_id, title, text, source) in its metadata.
