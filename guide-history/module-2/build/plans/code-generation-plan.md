# Code Generation Plan: Module 2 RAG over the Handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id from group(1) and title from group(2)
- [x] Store each match's start position to know where the heading is
- [x] For each rule, calculate text boundaries: starts after the heading line, ends at the next heading (or end of text)
- [x] Extract the text slice using string indices
- [x] Strip whitespace from text using `.strip()`
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts
- [ ] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v` to verify 12 rules
- [ ] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v` to verify content boundaries

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `question_vector = embed_question(question)` to get the question embedding
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query Chroma: `results = collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract the first result set: `ids = results['ids'][0]`, `distances = results['distances'][0]`, `metadatas = results['metadatas'][0]`
- [x] Initialize empty passages list
- [x] Loop through results using `zip(ids, distances, metadatas)`
- [x] For each result, calculate `score = max(0, min(1, 1 - distance))` to clamp to [0, 1]
- [x] Extract metadata fields: rule_id, title, text, source
- [x] Build passage dict with all fields including score
- [x] Append passage to passages list
- [x] Return passages list (already sorted best-first by Chroma)
- [ ] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v` to verify best match comes first
- [ ] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v` to verify structure and scoring

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply: `mentioned_ids = RULE_ID.findall(reply)` (uses module-level pattern)
- [x] Build set of found IDs: `found_set = {p["rule_id"] for p in passages}`
- [x] Filter mentioned IDs to keep only those in found_set
- [x] Deduplicate while preserving order: use `list(dict.fromkeys([id for id in mentioned_ids if id in found_set]))`
- [x] Return the filtered list
- [ ] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v` to verify filtering
- [ ] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v` to verify integration with handler

## Step 4: Run all unit tests
- [ ] Run `uv run pytest tests/test_module2.py -v` to verify all tests pass (live test skipped)
- [ ] Check that summary shows "passed" for all non-skipped tests

## Step 5: Build the index
- [ ] Run `uv run build_index.py` to build the full index with real embeddings
- [ ] Verify output ends with "Rules indexed: 12"
- [ ] Check that `chroma_data/` directory is created

## Step 6: Integration test with real queries
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify reply cites FIN-001 (Meals rule)
- [ ] Verify citations list contains only FIN-001 or other rules the reply actually mentions
- [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Verify no citation for FIN-099 appears (made-up rule filtered out)
- [ ] Verify confidence level indicates "unsure" or low confidence since FIN-099 doesn't exist

## Step 7: Code quality check
- [ ] Run `uv run check.py` to verify all quality checks pass
- [ ] Fix any issues reported before final submission

## Notes
- **Why this order:** Each step builds on the previous. Can't test search without split rules; can't test citation filtering without search working.
- **Incremental verification:** Test after each function to catch issues early.
- **Real vs. fake embeddings:** Unit tests use fake embedder, integration tests use real Gemini API.
- **Key required:** Integration tests (steps 5-6) require `GEMINI_API_KEY` in `.env` file.
