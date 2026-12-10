# Requirements: Module 2 RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of Gemini's training memory. The desk searches the handbook for rules closest to the question by meaning, gives those passages to Gemini as context, and shows as sources only the rules that the search actually found—never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into rule passages
**What:** `split_into_rules(text)` in `build_index.py` parses the cleaned handbook text and returns a list of 12 rule dicts, one per rule, in handbook order.

**Each dict contains:**
- `rule_id`: The rule identifier (e.g., "FIN-001") extracted from the heading
- `title`: The rule title (e.g., "Meals") extracted from the heading  
- `text`: The rule's content from after the heading to the start of the next heading, with leading/trailing whitespace stripped
- `full_content`: The combined text for embedding: `f"{rule_id} {title}\n\n{text}"`

**How it works:** The function uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule's text runs from the end of its heading to the start of the next heading (or end of handbook), ensuring no rule swallows the next one.

**Test:** `test_the_handbook_splits_into_its_12_rules()` verifies 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" in its text but not "FIN-003" (which starts the next rule).

---

### FR2: Search handbook by semantic similarity
**What:** `search(question)` in `handbook_search.py` returns the TOP_K (5) handbook passages most relevant to the question, ordered best-first.

**Each passage dict contains:**
- `rule_id`, `title`, `text`, `source`: From Chroma metadata
- `score`: How close the passage is to the question, from 0 (unrelated) to 1 (identical meaning)

**How it works:** 
1. Use `embed_question()` to convert the question into a vector (Gemini embedding, task type RETRIEVAL_QUERY)
2. Use `open_collection()` to access the Chroma index built by `build_index.py`
3. Query Chroma for the TOP_K closest passages by cosine similarity
4. Calculate score as `1 - distance`, clamped to [0, 1] range with `max(0, min(1, score))`

**Test:** `test_the_closest_rule_comes_first()` verifies the fake embedder points to FIN-003 and it scores > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending score order, [0,1] range, and all required fields.

---

### FR3: Filter citations to real rule IDs only
**What:** `found_rule_ids(reply, passages)` in `handbook_search.py` returns the rule IDs that Gemini's reply mentions AND that the search actually found, in the order the reply first names them.

**How it works:**
1. Extract all rule IDs from the reply using the RULE_ID pattern `\b[A-Z]+-\d{3}\b` (case-sensitive)
2. Build a set of rule IDs present in the passages list
3. Keep only reply IDs that appear in the passages, preserving first-mention order and deduplicating

**Example:** If passages contain FIN-001 and FIN-003, and the reply says "Per FIN-099 and FIN-001, meals are covered (FIN-001)", the function returns `["FIN-001"]` only—FIN-099 is filtered out as made-up, and the duplicate FIN-001 appears once.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies filtering. `test_a_made_up_rule_is_never_shown_as_a_source()` checks FIN-099 is excluded from citations even though Gemini named it.

---

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A rule ID that the search didn't find must never appear as a source/citation to the user.

**How code enforces it:** `found_rule_ids()` acts as a filter between Gemini's reply and the user-facing citations. Only IDs present in the search's passages list are returned. The handler uses this filtered list to build the citations array, so made-up IDs like FIN-099 are excluded even if Gemini mentions them in the reply text.

**Test verification:** `test_a_made_up_rule_is_never_shown_as_a_source()` simulates a reply mentioning FIN-099 when only FIN-001 and FIN-011 were found, and verifies citations contain only FIN-001.

### G2: No data leakage between rules
**What must never happen:** One rule's text must not include the next rule's content.

**How code enforces it:** `split_into_rules()` stops each rule's text at the next heading (the line matching `RULE_ID_PATTERN`), ensuring clean boundaries between rules.

**Test verification:** `test_each_rule_has_its_id_title_and_text()` checks FIN-001's text contains its own content ("2,500") but not "FIN-003" (the next rule's ID).

### G3: Accurate search scores
**What must never happen:** Search scores must stay in [0, 1] range, where 0 means unrelated and 1 means identical.

**How code enforces it:** `search()` calculates score as `1 - distance` and clamps it with `max(0, min(1, score))` to guarantee the range even if Chroma returns unexpected values.

**Test verification:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

### G4: Preserve given functionality
**What must never happen:** The given helpers (`open_collection()`, `embed_question()`, download, embedding, ChromaDB setup), other modules' code (`handler.py`, `main.py`, `ui/`), and the locked test file must not be modified.

**How code enforces it:** Only three functions are edited: `split_into_rules()` in `build_index.py`, and `search()` and `found_rule_ids()` in `handbook_search.py`. All other code remains unchanged.

**Test verification:** Manual review during code review. The module checklist explicitly lists what must not change.

---

## Success Criteria

Each criterion verified with real output:

1. **Unit tests pass:** `uv run pytest tests/test_module2.py` shows all tests passed (live test skipped)
2. **Index builds successfully:** `uv run build_index.py` ends with "Rules indexed: 12"  
3. **Real question cites correct rule:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only rules the reply actually names
4. **Made-up rule filtered out:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. **Code quality checks pass:** `uv run check.py` passes every line
