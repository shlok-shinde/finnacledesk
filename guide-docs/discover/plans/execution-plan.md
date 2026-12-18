# Module 2 execution plan

## Files to change

1. **`build_index.py`** (modify): fill `split_into_rules(text)` to parse the handbook into 12 rule dicts (about 30 lines, replacing the `raise NotImplementedError`).

2. **`handbook_search.py`** (modify): fill `search(question)` to find TOP_K closest passages (about 20 lines), and `found_rule_ids(reply, passages)` to filter and order IDs (about 10 lines).

3. **`tests/test_module2_extra.py`** (create): four extra tests that the locked file does not cover:
   - `test_last_rule_includes_text_to_end_of_handbook`: assert AUTO-001's text includes "Track the claim with its reference number" (the last line of the handbook).
   - `test_search_returns_top_k_passages`: with a fake index of 10 rules, assert `len(search(...)) == TOP_K` (5).
   - `test_found_rule_ids_deduplicates_and_preserves_order`: reply names `FIN-003, FIN-001, FIN-003` again, passages have FIN-001 and FIN-003, assert result is `["FIN-003", "FIN-001"]` (deduplicated, first mention order).
   - `test_found_rule_ids_with_no_matches`: reply names only made-up IDs (FIN-099, FIN-100), passages have FIN-001, assert result is `[]`.

## Tests to run

1. **`uv run pytest tests/test_module2.py`**: locked tests (8 tests total, 7 run, 1 live test skipped). All 7 must pass.
2. **`uv run pytest tests/test_module2_extra.py`**: the 4 extra tests. All must pass.
3. **`uv run pytest`** (all tests): confirms no test file is broken (Module 1 and Module 2 tests).
4. **`uv run build_index.py`**: must end with "Rules indexed: 12", confirming `split_into_rules()` found all 12 rules.
5. **`uv run ask.py "What is my meal limit?" --as E012`**: must cite FIN-001 in the `citations` list, and the citations must list only FIN-001 or other rules the reply names.
6. **`uv run ask.py "What does rule FIN-099 say?" --as E012`**: must show no citation for FIN-099 (because the search never found it).
7. **`uv run check.py`**: all 7 checks must print `PASS`.

## What we will not do (out of scope for Module 2)

- Conversation history (Module 3).
- Re-ranking passages beyond Chroma's cosine similarity.
- Highlighting the matched text in citations.
- Fallback to web search when the handbook has no answer.
- Updating the index automatically when the handbook changes (run `build_index.py` manually).

## Work estimate

- Code: 30 lines in `split_into_rules()`, 20 lines in `search()`, 10 lines in `found_rule_ids()`, 70 lines in `tests/test_module2_extra.py`. About 20 minutes.
- Test run: 10 minutes (the fake index in the locked tests is already set up, and `build_index.py` takes about 2 minutes to embed 12 rules).
- Live ask.py tests and check.py: 10 minutes.
- Total: about 40 minutes of focused work.
