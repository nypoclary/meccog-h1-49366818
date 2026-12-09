# Method

MecCog Step 1 submission.

- **Team:** 49366818
- **Hypothesis:** H1 — "In some types of non-Alzheimer's, non-aged human brain cells, for example astrocytes, APOE4 causes reduced endosome pH compared with APOE3."
- **Submission date:** 2026-12-09

---

## 1. Who did the work

A person and one agent (`both`). The agent (Claude Code) ran the searches, screened titles/abstracts, fetched full text, extracted findings with verbatim quotes, built the spreadsheet and wrote the local validator. The person (team leader) set the task, the inclusion rules and the time limit, and reviewed every row of the spreadsheet against the saved quotes before submission.

## 2. Model and version

`claude-opus-5-5` (Claude Opus 5.5), running in the Claude Code desktop app (Code tab) on Windows, calling PubMed E-utilities and the Europe PMC REST API from local Python scripts.

## 3. How papers were found

- Seed: Prasad H, Rao R. PNAS 2018 (PMID 29946028).
- PubMed esearch (retmax 40 each; hit counts in brackets): `APOE4 endosomal pH` (52), `ApoE4 astrocyte endosome acidification NHE6` (1), `APOE4 endolysosomal pH iPSC` (6), `ApoE4 vacuolar ATPase endosome` (1), `APOE4 endosome acidification` (5), `APOE4 lysosomal pH astrocytes` (24), `apolipoprotein E4 endosomal pH` (41), `APOE4 NHE6 endosome` (7), `APOE4 endolysosomal acidification microglia` (**0 — returned nothing**).
- Europe PMC citations endpoint for the seed: 152 citing papers.
- Reference chasing: the reference lists of included papers (Nyberg 2025 refs 34/36/37, Krogsaeter 2025 ref 26) were checked for further pH papers; this added no new records: it pointed to Larramona-Arcas 2020 and Lee 2023 (Cell Rep), both already among the 206 search records (Lee 2023 is excluded below).
- **Screening:** 206 unique records → title screen for APOE + (pH / acidification / endosome / lysosome / NHE / V-ATPase) → 13 shortlisted (the 5 included papers plus the 8 listed below) → full text or abstract searched for sentences mentioning pH/acidification together with an E3/E4 comparison → **5 included**.
- Inclusion: an APOE4 vs APOE3 comparison (isogenic iPSC, knock-in/TR mice, or APOE-expressing cells) with a measured pH or acidification readout of endosomes or endolysosomal/lysosomal compartments (including surrogate readouts such as LysoTracker, scored as Directness class 3).
- Excluded after screening, with reasons: Xian 2018 eLife (30375977) and Pohlkamp 2021 eLife (34617884): they change endosomal pH with NHE6 inhibition/knockout but do not compare E4 and E3 endosomal pH. Prasad 2018 JBC (29567836): its abstract only says pH was "regulated" in an apoE4 astrocyte model, with no E3 comparison. Hellén 2025 (40457456, iPSC microglia): bafilomycin experiments, no E3 vs E4 pH measurement found. Lee 2023 (37777962): abstract has no pH measurement, and the full text was not reachable. Lin 2018 Neuron (29861287), Fernandez 2022 (34919811) and Bhattacharya 2026 (43026723) were queued but not screened in full because of the time limit.

## 4. How full text was obtained

PubMed efetch gave the metadata (PMID, DOI, PMCID). For full text we tried NCBI PMC efetch (`db=pmc`) first and Europe PMC `fullTextXML` second. We had put Europe PMC first, but it repeatedly timed out (ReadTimeout) during the session. 4 of 5 included papers had full text from NCBI PMC. **1 of 5 (20%) was abstract-only:** Prasad & Rao 2018 PNAS (PMC6048470). It is in PMC but not in the open-access subset, and Europe PMC returned no XML. Its three findings come from the abstract, and all their statistics are marked `full_text_unavailable`.

## 5. What a human checked

The person reviewed every row (9 findings) against the verbatim quote saved in `evidence.jsonl`. They checked direction of effect, genotype comparison, experimental system and the directness class/strength. Automated checks (`validate.py`): every quote is a verbatim substring of the fetched source text (checked in `build.py` before writing), every finding has an evidence entry, and every PMID was re-fetched from PubMed with its DOI matching the sheet.

## 6. Anything else

- **Hypothesis boundary.** Only P1 (astrocytes) measures *endosomal* pH and finds it lower in APOE4 (supports). P2 (human iPSC brain endothelial cells) measures endosomal pH and finds it *higher* in APOE4 (contradicts). P3–P5 measure *lysosomal / acidic-organelle* pH or LysoTracker and all find APOE4 compartments *less* acidic. We recorded these as contradicting, at class 3, because the compartment differs from the hypothesis's "endosome". The exception is P3.F2 (more V-ATPase V0D1 protein in APOE4, without a lower pH), which is a surrogate readout and is labelled MIXED.
- Most systems are not human brain cells in vivo: mouse cells expressing human APOE (P3, P5), a mouse neuroblastoma line (P4), and human iPSC-derived cells (P2). This is noted in each Experimental system cell. P5's effect appeared only after prolonged time in culture (25 DIV), which is relevant to the "non-aged" qualifier.
- Krogsaeter 2025 cites the seed paper as reporting astrocyte *lysosomal* pH 5.20 (E4) vs 4.08 (E3). We could not verify this from the seed's abstract, so it is mentioned in the P4.F1 description only and is not recorded as a P1 finding.
- Effect sizes in pH units (0.14 units, 4.30 vs 5.86) do not fit the allowed formats (%, x, d=), so they are given in the description with Effect size = `qualitative`.
- Where a panel shows only significance stars that we did not read off the figure, P is the threshold the text states ("significant" → `<0.05`), or N/A.
- Paper rows leave the finding columns empty, and finding rows leave DOI/type/PMID empty, following the official example and validator. The "never blank" rule applies to the columns that belong to each row type.
- Time limit: about 20 minutes, so coverage is deliberately narrow (5 papers).

---

## Code and prompts

- `work/search.py`: PubMed searches and the Europe PMC citation pull. Output: `work/candidates.tsv`.
- `work/fetch2.py`: metadata and full-text fetch, plus pH sentence screening.
- `build.py`: findings data, verbatim-quote check, writes `H1_submission.xlsx` and `evidence.jsonl`.
- `validate.py`: local pre-check. `validate_submission.py` is the official validator.
- `RULES.md`: format rules taken from the template, the example and the official validator.
