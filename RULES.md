# RULES.md — format rules learned in Step 0

Sources: `submission_template.xlsx` (sheets: Submission, Method, "How to fill this in"),
`submission_example.xlsx`, and the bundled official `validate_submission.py` (v2).
Where the brief and the official files disagree, the official files win (noted below).

## Workbook
- Sheets: **Submission** (data), **Method** (7 labelled rows, value in column B), **How to fill this in** (guide; keep).
- Submission row 1: 19 labels, unchanged: Hypothesis | DOI | Paper/source type | PubMed ID | Paper/Finding ID |
  Finding description | Finding quote | Finding summary | Finding relevance | Experimental system | Data location |
  Effect size | Effect size provenance | P value | P value provenance | Sample size | Sample size provenance |
  Directness class | Directness strength.
- Row 2: hypothesis in **A2 only**, verbatim. Row 3+: blocks (paper row, then its finding rows). Column A is empty from row 3 on.
- Order papers by relevance, P1 first.

## Paper row
- Filled: B DOI (bare, e.g. `10.1523/JNEUROSCI.1400-19.2019`), C source type, D PubMed ID (digits, stored as text), E ID `P1`, `P2`, … sequential.
- **Finding columns F–S are left empty** (template guide + example). The validator *errors* if R/S are non-empty on a paper row, so N/A is NOT written there.

## Finding row
- E ID `P<n>.F<m>`, m sequential from 1 within the paper. B, C, D left empty (template guide + example).
- F description (state direction; prefix `CONTRADICTING:` for findings against the hypothesis, as in the example).
- G quote: verbatim sentence from the paper (or N/A). H summary: `(APOE3 -> APOE4) -> (effect)` arrow style, with `[CONTRADICTS ...]` tag when against.
- I relevance: number 0–1 (stored as text like `0.9`).
- J experimental system: cell type, species, model type, genotypes, assay, plus `Caveat:` notes; abstract-only noted here.
- K data location: panel-level (`Fig 1E-F`), or `Abstract (full text paywalled)`.
- L effect size: `40%`, `2.5x`, `d=3.7`, `qualitative`, or `N/A`. N P value: `0.03` / `<0.001` / N/A (never estimated). P sample size: `12` / `8-12` / N/A.
- M/O/Q provenance (dropdown): printed_in_text, visual_only, estimated_from_figure (value needs leading `~`; never for P), supplement_only,
  not_found_in_source, full_text_unavailable, ambiguous_panel. A value of N/A requires an "absent" code (not_found_in_source / full_text_unavailable /
  ambiguous_panel); a real value requires a non-absent code.
- R directness class: `1`–`5` (1 direct; 2 indirect input; 3 indirect output; 4 both indirect; 5 other).
- S directness strength: `1 very strong` … `5 very weak` (1 = strongest).

## Categorical values
- C: PubMed published, PubMed preprint, Web article, Database, Other.
- Method B6 (Who did the work): person, agent, both, collab. B7 model with exact version.

## Blank-cell rule — reconciliation
The brief says "never leave a blank cell". The official guide says "every cell carries a value or N/A" but *also* says to leave finding columns
empty on paper rows and DOI/type/PMID empty on finding rows, the example does exactly that, and the official validator rejects R/S on paper rows.
**Decision: follow the example** — every column that applies to the row type is filled (value or N/A); the structurally inapplicable cells stay empty.

## Content rules (from the brief)
- Findings against the hypothesis or null are included. Model systems are included.
- Every finding needs a verbatim quote saved in `evidence.jsonl`; no invented numbers.
- Identifiers come only from PubMed/Europe PMC metadata.
