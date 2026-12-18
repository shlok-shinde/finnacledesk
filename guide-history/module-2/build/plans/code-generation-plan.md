# Module 2 code generation plan

Each step has a checkbox. I'll tick it in the same turn as I complete the step.

## Step 1: Fill `split_into_rules(text)` in `build_index.py`

- [x] 1.1. Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (each match has groups: rule_id and title).
- [x] 1.2. Build a list of matches with their positions: `[(match.group(1), match.group(2), match.start(), match.end()) for match in matches]`.
- [x] 1.3. For each rule, slice the text from the end of its heading to the start of the next heading (or to the end of the text for the last rule).
- [x] 1.4. For each rule, build a dict with:
  - [x] 1.4.1. `rule_id`: group 1 from the match.
  - [x] 1.4.2. `title`: group 2 from the match.
  - [x] 1.4.3. `text`: the sliced text, with `.strip()` to remove leading/trailing whitespace.
  - [x] 1.4.4. `full_content`: `f"{rule_id} {title}\n\n{text}"`.
- [x] 1.5. Return the list of rule dicts in handbook order.

## Step 2: Fill `search(question)` in `handbook_search.py`

- [x] 2.1. Call `embed_question(question)` to get the query vector.
- [x] 2.2. Call `open_collection()` to get the Chroma collection.
- [x] 2.3. Call `collection.query(query_embeddings=[query_vector], n_results=TOP_K)` to find the closest passages.
- [x] 2.4. Unpack the result: `ids = result["ids"][0]`, `distances = result["distances"][0]`, `metadatas = result["metadatas"][0]`.
- [x] 2.5. For each passage (zip ids, distances, metadatas), build a dict with:
  - [x] 2.5.1. `rule_id`: from metadata `["rule_id"]`.
  - [x] 2.5.2. `title`: from metadata `["title"]`.
  - [x] 2.5.3. `text`: from metadata `["text"]`.
  - [x] 2.5.4. `source`: from metadata `["source"]`.
  - [x] 2.5.5. `score`: `max(0.0, min(1.0, 1.0 - distance))` (clamped to [0, 1]).
- [x] 2.6. Return the list of passage dicts (already best-first from Chroma).

## Step 3: Fill `found_rule_ids(reply, passages)` in `handbook_search.py`

- [x] 3.1. Extract all rule IDs from the reply: `all_ids = RULE_ID.findall(reply)` (case-sensitive, uppercase only).
- [x] 3.2. Build a set of IDs the search found: `found_set = {p["rule_id"] for p in passages}`.
- [x] 3.3. Filter and deduplicate: keep only IDs in `found_set`, preserving first-mention order.
- [x] 3.4. Return the filtered list.

## Step 4: Create `tests/test_module2_extra.py`

- [x] 4.1. Add imports: `pytest`, `re`, `uuid`, `chromadb`, `Path`, `build_index`, `handbook_search`.
- [x] 4.2. Write `test_last_rule_includes_text_to_end_of_handbook`:
  - [x] 4.2.1. Load and parse the saved handbook: `rules = build_index.split_into_rules(build_index.clean_markdown(HANDBOOK.read_text()))`.
  - [x] 4.2.2. Find AUTO-001: `auto = next(r for r in rules if r["rule_id"] == "AUTO-001")`.
  - [x] 4.2.3. Assert its text includes the last line: `"Track the claim with its reference number" in auto["text"]`.
- [x] 4.3. Write `test_search_returns_top_k_passages`:
  - [x] 4.3.1. Create a fake collection with 10 rules (monkeypatch `open_collection` and `embed_question`).
  - [x] 4.3.2. Call `handbook_search.search("test question")`.
  - [x] 4.3.3. Assert `len(passages) == handbook_search.TOP_K` (5).
- [x] 4.4. Write `test_found_rule_ids_deduplicates_and_preserves_order`:
  - [x] 4.4.1. Reply: `"Per FIN-003, meals (FIN-001) and local travel. See FIN-003 again."`.
  - [x] 4.4.2. Passages: `[{"rule_id": "FIN-001"}, {"rule_id": "FIN-003"}]`.
  - [x] 4.4.3. Assert `handbook_search.found_rule_ids(reply, passages) == ["FIN-003", "FIN-001"]` (first mention order, deduplicated).
- [x] 4.5. Write `test_found_rule_ids_with_no_matches`:
  - [x] 4.5.1. Reply: `"See FIN-099 and FIN-100."` (both made-up).
  - [x] 4.5.2. Passages: `[{"rule_id": "FIN-001"}]`.
  - [x] 4.5.3. Assert `handbook_search.found_rule_ids(reply, passages) == []`.

## Step 5: Run all tests and verify success criteria

- [x] 5.1. Run `uv run pytest tests/test_module2.py` and confirm 7 passed, 1 skipped (the live test).
- [x] 5.2. Run `uv run pytest tests/test_module2_extra.py` and confirm all 4 passed.
- [x] 5.3. Run `uv run pytest` (all tests) and confirm all passed (Module 1 + Module 2).
- [x] 5.4. Run `uv run build_index.py` and confirm it ends with "Rules indexed: 12".
- [x] 5.5. Run `uv run ask.py "What is my meal limit?" --as E012` and confirm JSON output has `citations` with FIN-001 (and only FIN-001 or other rules the reply names).
- [x] 5.6. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and confirm JSON output has no citation for FIN-099.
- [x] 5.7. Run `uv run check.py` and confirm all 7 checks print `PASS`.

## Step 6: Write test report

- [x] 6.1. Create `guide-docs/build/test-report.md` with the real output from each test run, quoted exactly, and a summary table.
