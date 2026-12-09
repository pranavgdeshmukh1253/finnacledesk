# Execution Plan: Module 2 RAG over the Handbook

## Files to Change (in order)

### 1. `build_index.py` — Implement `split_into_rules()`
**What:** Fill the `split_into_rules(text)` function that parses the cleaned handbook markdown into 12 rule passages.

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all heading matches in the text
- For each match, extract rule_id (group 1) and title (group 2)
- Extract the text from after the heading to the start of the next heading (or end of text)
- Strip whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, and full_content

**Why first:** The index builder depends on this to split the handbook before embedding. Must work before we can test search.

---

### 2. `handbook_search.py` — Implement `search()`
**What:** Fill the `search(question)` function that returns TOP_K closest passages by cosine similarity.

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection: `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- Extract results from the query response (ids, distances, metadatas from index 0)
- For each result, calculate score as `max(0, min(1, 1 - distance))`
- Build passage dict with rule_id, title, text, source (from metadata) and score
- Return list of passages in best-first order (Chroma already sorts by distance ascending)

**Why second:** Search must work before we can test citation filtering. Depends on the index built by step 1.

---

### 3. `handbook_search.py` — Implement `found_rule_ids()`
**What:** Fill the `found_rule_ids(reply, passages)` function that filters rule IDs to only those the search found.

**Changes:**
- Extract all rule IDs from reply using `RULE_ID.findall(reply)` (the pattern defined at module level)
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Filter reply IDs to keep only those in the passages set
- Preserve first-mention order and deduplicate (use dict.fromkeys() or manual loop)
- Return the filtered list

**Why third:** This is the final piece. Depends on search() working so passages have the expected structure.

---

## Tests to Run

### Unit tests
Run `uv run pytest tests/test_module2.py -v` after each function is complete:
- After step 1: `test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` should pass
- After step 2: `test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` should pass
- After step 3: `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` should pass

### Integration tests
After all three functions are complete:
1. Build the index: `uv run build_index.py` (should end with "Rules indexed: 12")
2. Test real question: `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
3. Test made-up rule: `uv run ask.py "What does rule FIN-099 say?" --as E012` (should show no FIN-099 citation)
4. Code quality: `uv run check.py` (should pass all lines)

---

## What We Will NOT Do

- **No changes to given helpers:** `open_collection()`, `embed_question()`, download, embedding, ChromaDB setup in `build_index.py` remain untouched
- **No changes to handler or UI:** `handler.py`, `main.py`, and `ui/` already handle the search results correctly
- **No changes to locked test:** `tests/test_module2.py` is read-only
- **No new features:** No query expansion, re-ranking, relevance threshold, or search result caching—only the three required functions
- **No library changes:** Keep `chromadb==1.5.9` and all other dependencies as pinned in `pyproject.toml`

---

## Work Estimate

**Scope:** Three functions totaling approximately 50-60 lines of code
**Risk:** Low — well-defined interfaces, comprehensive tests, stable dependencies
**Dependencies:** Requires GEMINI_API_KEY in `.env` for integration tests (building index and live queries)
