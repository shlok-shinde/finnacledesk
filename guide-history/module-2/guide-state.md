# G.U.I.D.E. state - Module 2

Module: 2 - RAG over the handbook (three functions: `split_into_rules()`, `search()`, `found_rule_ids()`).
Deliverable: fill the three functions so the desk answers from the handbook, with verified sources.

## Stage

- [x] Start (2026-12-18T09:07:18Z): read given files, locked tests, checklist, saved handbook; Module 1 complete.
- [x] Requirements questions: written (2026-12-18T09:07:18Z); student answered all five as A (2026-12-18T10:13:47Z).
- [x] Requirements: `requirements.md` written (2026-12-18T10:13:47Z); approved (2026-12-18T10:15:22Z).
- [x] User stories: not requested by the module prompt; skipped.
- [x] Execution plan: written (2026-12-18T10:16:14Z); approved (2026-12-18T10:17:49Z).
- [x] Code generation plan: written (2026-12-18T10:17:20Z); approved (2026-12-18T10:19:05Z).
- [x] Code and test run: done (2026-12-18T10:27:14Z); approved (2026-12-18T10:30:48Z).
- [x] Finish: audit entry and guide-state updated (2026-12-18T10:28:01Z); ready to commit with message "Module 2: answers from the handbook".

## Notes

- Module 1 is complete and committed (2026-12-18T08:07:26Z, commit 20e86bd "Module 1: the Gemini call").
- Locked: `tests/test_module2.py`, the given helpers in `build_index.py` (download, clean_markdown, embed_passages, build_index), the given helpers in `handbook_search.py` (open_collection, embed_question), and all of `handler.py`, `main.py`, `ui/`.
- The handbook has 12 rules (FIN-001 to FIN-014, with gaps), saved in `handbook/finance-policy.md`.
- Locked dependency versions from `uv.lock`: chromadb 1.5.9 (as pinned in the brief).
