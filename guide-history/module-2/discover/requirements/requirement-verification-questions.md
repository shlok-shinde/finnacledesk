# Module 2 requirement-verification questions

Five questions before I write `requirements.md`. Each has options A-D plus "Other", my
recommended option marked, and a one-line reason. Please fill the `[Answer]:` line under each.

## Q1. How do we know where a rule's text ends?

| Option | Meaning |
|---|---|
| A (recommended) | At the start of the next heading that RULE_ID_PATTERN matches (a line starting with `### **`, then a capital-hyphen-digits ID), or at the end of the handbook text if it's the last rule. |
| B | At the first blank line after the rule's paragraph. |
| C | At any heading (even if RULE_ID_PATTERN doesn't match it). |
| D | Other (please describe) |

Reason for A: the handbook has section headings (`## **Who approves a claim**`) that aren't rules, so a rule's text must stop only at the next rule heading (one that RULE_ID_PATTERN matches), and the brief says "A rule's text runs from the end of its heading to the start of the next heading."

[Answer]: A

## Q2. If Chroma returns a cosine distance outside [0, 1] (rare, but possible with floating-point rounding), how should the score be clamped?

| Option | Meaning |
|---|---|
| A (recommended) | Clamp to [0, 1]: `max(0.0, min(1.0, 1.0 - distance))`, so a distance slightly above 1.0 becomes score 0.0, and a negative distance becomes score 1.0. |
| B | Raise an exception if distance is outside [0, 1]. |
| C | Don't clamp; return the raw `1.0 - distance` even if it's outside [0, 1]. |
| D | Other (please describe) |

Reason for A: the brief says "kept between 0 and 1," and the locked test asserts `all(0.0 <= s <= 1.0 for s in scores)`, so clamping is required.

[Answer]: A

## Q3. When `found_rule_ids()` returns rule IDs "in the order the reply first names them," what if the reply names the same rule twice?

| Option | Meaning |
|---|---|
| A (recommended) | Each rule ID appears at most once in the list, at the position where the reply first mentions it. |
| B | The rule ID appears multiple times, once for each mention in the reply. |
| C | Deduplicate, but keep the last mention's position. |
| D | Other (please describe) |

Reason for A: the desk shows citations as a list of unique sources, so each rule ID should appear once; "in the order the reply first names them" means the first occurrence decides the position.

[Answer]: A

## Q4. Should `found_rule_ids()` match rule IDs case-sensitively?

| Option | Meaning |
|---|---|
| A (recommended) | Case-sensitive: only `FIN-001` matches; `fin-001` or `Fin-001` do not. |
| B | Case-insensitive: `FIN-001`, `fin-001`, `Fin-001` all match. |
| C | Normalize to uppercase before matching. |
| D | Other (please describe) |

Reason for A: the handbook uses uppercase IDs (FIN-001, AUTO-001), Gemini is instructed to cite uppercase IDs, and the RULE_ID pattern in `handbook_search.py` is `r"\b[A-Z]+-\d{3}\b"` (uppercase only), so case-sensitive matching is consistent with the system's design.

[Answer]: A

## Q5. Should I add my own test file alongside the locked tests?

| Option | Meaning |
|---|---|
| A (recommended) | Yes: `tests/test_module2_extra.py`, covering edge cases such as a rule with no text, a reply with no rule IDs, and a reply naming only made-up IDs. |
| B | No extra tests; the locked file is enough. |
| C | Yes, but only one or two edge-case tests. |
| D | Other (please describe) |

Reason for A: the locked tests cover the happy path (12 rules split, closest rule first, made-up ID not shown as source), but edge cases (empty text, no IDs in reply, all IDs made-up) would ensure robustness, and the checklist allows an extra test file.

[Answer]: A
