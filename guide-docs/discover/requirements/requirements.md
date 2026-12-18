# Module 2 requirements: RAG over the handbook

## Goal

Fill three functions so FinnacleDesk answers Finance questions from the company's handbook instead of from Gemini's memory. The desk splits the handbook into one passage per rule, embeds each with Gemini, finds the passages closest to the question by meaning (cosine similarity of embeddings), gives them to Gemini, and shows as sources only the rule IDs that (a) the search found and (b) the reply names. A made-up rule ID such as FIN-099 never appears as a source, so the finance team can trust every citation.

## Functional requirements

Each requirement has one test that proves it, either in the locked `tests/test_module2.py` or the extra test file `tests/test_module2_extra.py`.

**R1. Split the handbook into one passage per rule.** `split_into_rules(text)` in `build_index.py` uses the given `RULE_ID_PATTERN = re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)` to find all rule headings. Each heading has two capture groups: the rule ID (e.g. `FIN-001`) and the title (e.g. `Meals`). A rule's text starts after its heading and runs to the start of the next rule heading (the next line that RULE_ID_PATTERN matches), or to the end of the handbook if it's the last rule. Section headings like `## **Who approves a claim**` don't match the pattern, so they're part of the preceding rule's text. Each rule is a dict with `rule_id`, `title`, `text` (trimmed with `.strip()`), and `full_content = f"{rule_id} {title}\n\n{text}"` (the text that is embedded). Return the list in handbook order. *Locked test:* `test_the_handbook_splits_into_its_12_rules`, `test_each_rule_has_its_id_title_and_text`. *Extra test:* `test_last_rule_includes_text_to_end_of_handbook`.

**R2. Find the closest passages by meaning.** `search(question)` in `handbook_search.py` calls `embed_question(question)` to turn the question into a vector (Gemini `gemini-embedding-2` with `RETRIEVAL_QUERY` task type), then `open_collection()` to get the Chroma collection, then `collection.query(query_embeddings=[...], n_results=TOP_K)` to find the TOP_K (5) closest passages. Chroma returns `{"ids": [[...]], "distances": [[...]], "metadatas": [[...]], ...}` (nested lists, one inner list per query). Unpack the first inner list of each. For each passage, build a dict with `rule_id`, `title`, `text`, `source` (all from the metadata), and `score = max(0.0, min(1.0, 1.0 - distance))` (clamped to [0, 1]). Return the list best-first (Chroma already returns them sorted by distance, so keep that order). *Locked test:* `test_the_closest_rule_comes_first`, `test_passages_are_best_first_with_all_their_fields`. *Extra test:* `test_search_returns_top_k_passages`.

**R3. Keep only rule IDs the search found.** `found_rule_ids(reply, passages)` in `handbook_search.py` uses the given `RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")` to extract all IDs from the reply (case-sensitive: `FIN-001` matches, `fin-001` doesn't), keeps only those in `{p["rule_id"] for p in passages}` (the IDs the search found), and returns them in the order the reply first names each one, deduplicated (each ID appears at most once, at the position where the reply first mentions it). If the reply names no rule that the search found, return an empty list. *Locked test:* `test_only_rule_ids_the_search_found_are_kept`, `test_a_made_up_rule_is_never_shown_as_a_source`. *Extra test:* `test_found_rule_ids_deduplicates_and_preserves_order`, `test_found_rule_ids_with_no_matches`.

**R4. Embeddings use the right task type.** The given `embed_passages()` in `build_index.py` uses `task_type="RETRIEVAL_DOCUMENT"` for the handbook passages. The given `embed_question()` in `handbook_search.py` uses `task_type="RETRIEVAL_QUERY"` for the question. This tells Gemini to optimize the embeddings for a retrieval task (documents vs. query), which improves search quality. *Implicitly covered by the locked live test.*

**R5. The index stores 12 rules.** `uv run build_index.py` ends with `Rules indexed: 12`, proving that all 12 rules from the saved handbook were split, embedded, and stored in Chroma. *Success criterion 2.*

**R6. Citations list only rules the reply names.** When the desk answers a question, `handler.py` searches the handbook, gives the passages to Gemini, and calls `found_rule_ids(reply, passages)` to decide which rules to show as sources. The citations list includes only rules that (a) the search found and (b) the reply names. If the reply mentions a made-up ID like FIN-099, it's not in the citations. *Locked test:* `test_a_made_up_rule_is_never_shown_as_a_source`. *Success criterion 3 and 4.*

## Guardrails (what must never happen)

**G1. Never show a made-up rule ID as a source.** `found_rule_ids()` returns only IDs that appear in `passages`, so a made-up ID like FIN-099 is never in the citations list, even if Gemini names it in the reply. This is enforced by filtering `RULE_ID.findall(reply)` through `{p["rule_id"] for p in passages}`.

**G2. Never swallow the next rule.** A rule's text must stop at the next rule heading (one that RULE_ID_PATTERN matches), not run to the end of the handbook. This is enforced by slicing the text from the end of one heading to the start of the next.

**G3. Never change the given helpers.** The download, `clean_markdown()`, `embed_passages()`, and `build_index()` in `build_index.py` stay as given. `open_collection()` and `embed_question()` in `handbook_search.py` stay as given. `handler.py`, `main.py`, and `ui/` stay as given. Git history will show only `build_index.py` (`split_into_rules()`), `handbook_search.py` (`search()`, `found_rule_ids()`), and the new extra test file changed.

## Success criteria (how we know it works)

1. `uv run pytest tests/test_module2.py` passes all tests except the one marked `live` (which is skipped unless `RUN_LIVE=1`).
2. `uv run build_index.py` ends with "Rules indexed: 12".
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 (because the search never found it).
5. `uv run check.py` passes every check (all lines say `PASS`).

Estimated size: about 30 lines in `split_into_rules()`, 20 lines in `search()`, 10 lines in `found_rule_ids()`, plus 60 lines of extra tests.
